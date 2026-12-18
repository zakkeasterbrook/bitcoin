"""Block 78. Run with Python 3.9+ and no dependencies. No network calls."""
from fractions import Fraction
from hashlib import sha256
from struct import pack, unpack

if not __debug__:
    raise RuntimeError("Enable assertions")

header = bytes.fromhex(
    "01000000ef06fa30dd7275529ae9d2677998c4d507a07517d28b23e6e08ed2e700000000"
    "4ca77b8b243eee32a9b06a8bea33abd5cf517bf68eed73e7fa951f4f30d2a17e"
    "c6446949ffff001de4acd41c"
)

def digest(data):
    return sha256(sha256(data).digest()).digest()[::-1].hex()

assert digest(header) == "00000000a2886c95400fd3b263b9920af80b118b28fee5d2a162a18e4d9d8b2f"
stamp, bits, winner = unpack("<III", header[68:])
assert bits == 0x1d00ffff
target = (bits & 0x7fffff) << (8 * ((bits >> 24) - 3))
step = 1 << 18

def check(nonce, seconds):
    assert step < nonce < winner
    for shift in (-1, 0, 1):
        trial = header[:68] + pack("<III", stamp - seconds + shift, bits, nonce)
        answer = digest(trial)
        assert (int(answer, 16) <= target) == (shift == 0)
        if shift == 0:
            print(nonce, stamp - seconds, answer)
    return (winner // step - nonce // step) * step

D1 = check(348649101, 677)
D2 = check(310537107, 866)
# Each hit covers [D/r - seconds, D/r - seconds + 1) intersected with [0,1).
lo = Fraction(D2 - D1, 866 - 677 + 1)
hi = Fraction(D2, 866)
assert 0 < lo < hi
for rate in (lo, hi):
    a = Fraction(D1, rate) - 677
    b = Fraction(D2, rate) - 866
    assert -1 <= a <= 0 <= b <= 1 and b <= a + 1
# All inequalities are affine in reciprocal rate, hence hold between endpoints.
print("Excluded H/s, inclusive:", lo, "through", hi)
left = Fraction(D1, 200000) - 676
right = Fraction(D2, 200000) - 866
assert (left, right) == (Fraction(1036, 3125), Fraction(1206, 3125))
print("Phase left by these two hits at 200000 H/s:", float(left), "<= p <", float(right))
