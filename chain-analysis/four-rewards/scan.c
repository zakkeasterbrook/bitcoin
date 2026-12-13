// Offline replay of fixed historical headers. Pipe 132 headers to stdin.
// Output lists 32-bit prefix matches. verify.py applies each complete target.
#include <openssl/sha.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#if __BYTE_ORDER__ != __ORDER_LITTLE_ENDIAN__
#error "This scanner requires little-endian byte order"
#endif

static unsigned char headers[132][80];

static uint32_t recorded(int height) {
    uint32_t n;
    memcpy(&n, headers[height] + 76, 4);
    return n;
}

static void search(int height, uint32_t first, uint32_t last, int exhaustive) {
    const unsigned char *header = headers[height];
    const uint32_t actual = recorded(height);
    // Finish an 80-byte message from its precomputed first 64 bytes.
    // Then hash the 32-byte digest. The padding lengths are 640 and 256 bits.
    unsigned char tail[64] = {0}, second[64] = {0};
    memcpy(tail, header + 64, 12);
    tail[16] = second[32] = 0x80;
    tail[62] = 2;
    tail[63] = 0x80;
    second[62] = 1;
    SHA256_CTX base, mid;
    SHA256_Init(&base);
    mid = base;
    SHA256_Transform(&mid, header);

    for (uint32_t nonce = first; ; ++nonce) {
        SHA256_CTX x = mid, y = base;
        memcpy(tail + 12, &nonce, 4);
        SHA256_Transform(&x, tail);
        for (int k = 0; k < 8; ++k) {
            uint32_t word = __builtin_bswap32(x.h[k]);
            memcpy(second + 4 * k, &word, 4);
        }
        SHA256_Transform(&y, second);
        if (nonce == actual && y.h[7] != 0) abort();
        if (y.h[7] == 0 && (exhaustive || nonce < actual))
            printf("candidate %d %u %u\n", height, nonce, actual);
        if (nonce == last) break; // also terminates at UINT32_MAX
    }
}

int main(int argc, char **argv) {
    if (argc != 2 || (strcmp(argv[1], "intervals") && strcmp(argv[1], "all"))) return 2;
    if (fread(headers, 80, 132, stdin) != 132 || getchar() != EOF) return 3;
    unsigned long long total = 0;
    if (!strcmp(argv[1], "intervals")) {
        #pragma omp parallel for schedule(dynamic,16) reduction(+:total)
        for (int h = 1; h < 132; ++h) {
            uint32_t n = recorded(h), start = n & ~0x3ffffu;
            if (!start) start = 1;
            if (n < start) abort();
            search(h, start, n, 0);
            total += n - start + 1;
        }
    } else {
        #pragma omp parallel for schedule(dynamic,4) reduction(+:total)
        for (int part = 0; part < 12288; ++part) {
            uint32_t start = (uint32_t)part << 20;
            search(((int[]){64,127,131})[part/4096], start, start + 1048575u, 1);
            total += 1048576;
        }
    }
    printf("total %llu\n", total);
    return 0;
}
