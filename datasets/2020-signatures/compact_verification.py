"""Public-key recovery and independent signature verification for Bitcoin signed messages."""
import base64
import hashlib
import struct

from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import ec, utils

PRIME = 2**256 - 2**32 - 977
ORDER = int('FFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEBAAEDCE6AF48A03BBFD25E8CD0364141', 16)
GENERATOR = (
    int('79BE667EF9DCBBAC55A06295CE870B07029BFCDB2DCE28D959F2815B16F81798', 16),
    int('483ADA7726A3C4655DA4FBFC0E1108A8FD17B448A68554199C47D08FFB10D4B8', 16),
)
BASE58 = '123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz'


def dh(data):
    return hashlib.sha256(hashlib.sha256(data).digest()).digest()


def prefix(data):
    size = len(data)
    assert size < 65536, "Research records use messages smaller than 64 KiB"
    encoded_size = bytes([size]) if size < 253 else b'\xfd' + struct.pack('<H', size)
    return encoded_size + data


def add(first, second):
    if first is None:
        return second
    if second is None:
        return first
    x, y = first
    u, v = second
    if x == u and (y + v) % PRIME == 0:
        return None
    if first == second:
        slope = 3 * x**2 * pow(2*y, -1, PRIME)
    else:
        slope = (v-y) * pow(u-x, -1, PRIME)
    new_x = (slope**2 - x - u) % PRIME
    return new_x, (slope * (x - new_x) - y) % PRIME


def multiply(scalar, point):
    total = None
    while scalar:
        if scalar & 1:
            total = add(total, point)
        point = add(point, point)
        scalar >>= 1
    return total


def address(public_key):
    key_hash = hashlib.new('ripemd160', hashlib.sha256(public_key).digest()).digest()
    payload = b'\0' + key_hash
    encoded = payload + dh(payload)[:4]
    number = int.from_bytes(encoded, 'big')
    letters = []
    while number:
        number, digit = divmod(number, 58)
        letters.append(BASE58[digit])
    zeros = len(encoded) - len(encoded.lstrip(b'\0'))
    return '1' * zeros + ''.join(reversed(letters))


def verify(expected_address, signature_base64, digest):
    raw = base64.b64decode(signature_base64, validate=True)
    assert len(raw) == 65 and 27 <= raw[0] <= 34
    flag = raw[0] - 27
    recovery_id = flag % 4
    r = int.from_bytes(raw[1:33], 'big')
    s = int.from_bytes(raw[33:], 'big')
    assert 0 < r < ORDER and 0 < s < ORDER

    # Bitcoin's compact-signature prefix selects the ephemeral point R.
    x = r + (recovery_id // 2) * ORDER
    assert x < PRIME
    y_squared = (x**3 + 7) % PRIME
    y = pow(y_squared, (PRIME + 1)//4, PRIME)
    assert y**2 % PRIME == y_squared
    if y % 2 != recovery_id % 2:
        y = PRIME - y

    # Standard public-key recovery Q = r^-1 * (sR - hash(message)G).
    inv_r = pow(r, -1, ORDER)
    digest_int = int.from_bytes(digest, 'big')
    qx, qy = add(
        multiply(s*inv_r % ORDER, (x, y)),
        multiply(-digest_int*inv_r % ORDER, GENERATOR),
    )
    x_bytes = qx.to_bytes(32, 'big')
    if flag & 4:
        public_key = bytes([2 + (qy % 2)]) + x_bytes
    else:
        public_key = b'\x04' + x_bytes + qy.to_bytes(32, 'big')
    assert address(public_key) == expected_address
    key = ec.EllipticCurvePublicKey.from_encoded_point(ec.SECP256K1(), public_key)
    key.verify(utils.encode_dss_signature(r, s), digest, ec.ECDSA(utils.Prehashed(hashes.SHA256())))
    return public_key.hex()
