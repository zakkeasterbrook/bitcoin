// Reuse the OpenSSL scanner on one fixed header at a time.
#define main previous_main
#include "../four-rewards/scan.c"
#undef main

int main(void) {
    if (fread(headers[0], 80, 1, stdin) != 1 || getchar() != EOF) return 2;
    uint32_t n = recorded(0);
    #pragma omp parallel for schedule(dynamic)
    for (int64_t start=0; start<=n; start+=1048576) {
        uint32_t last = start+1048575 > n ? n : start+1048575;
        search(0, start, last, 1);
    }
    return 0;
}
