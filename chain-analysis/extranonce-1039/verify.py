"""Check the scan, original coinbases, March spends, statement keys and later spends."""
import base64
import csv
from cryptography.hazmat.primitives.asymmetric.utils import encode_dss_signature

from bitcoin import check_tx, digest, en, get_merkle, header, load, root, verify_signature
from scan import counters, scan
import ledger
import later

values = counters()
runs = scan(values)
assert sum(map(len, runs.values())) == 2501
assert max(g for g in runs if len(runs[g]) >= 4) == 1039
assert runs[1039] == [31521, 31748, 32673, 32898]
assert runs[-1039] == [32513]
print("Verified gap counts across 69,998 windows.")

blocks = {int(h): row for h, row in load("blocks.json").items()}
ids, public, hashes = {}, {}, {}
for h in sorted(blocks):
    hx, coinbase, others = blocks[h]
    hashes[h] = digest(bytes.fromhex(hx))[::-1].hex()
    b = header(hx, hashes[h])
    if h-1 in blocks:
        assert b[4:36][::-1].hex() == hashes[h-1]
    raw = bytes.fromhex(coinbase)
    assert raw[4:41] == b"\x01" + bytes(32) + b"\xff"*4
    assert en(raw[42:42+raw[41]]) == values[h]
    assert raw[-72:-70] == b"\x43\x41" and raw[-5] == 172
    assert int.from_bytes(raw[-80:-72], "little") == 5000000000
    public[h] = raw[-70:-5]
    ids[h] = digest(raw)[::-1].hex()
    assert get_merkle([digest(raw)] + [bytes.fromhex(k)[::-1] for k in others]) == b[36:68]
focus = {h for m in runs[1039] for h in range(m-1, m+2)}
assert focus <= blocks.keys()
print("Verified", len(blocks), "reward records including all twelve target blocks.")

ledger.check()
historical = load("historical-proofs.json")
big, = historical["seeds"]
payment = historical["transactions"][big]
assert big.startswith("4681ae54") and payment["i"][173][:2] == [ids[31748], 0]
assert payment["o"][0][0] == 19000 * 10**8
march = {row[0] for row in payment["i"]}
for k, record in load("spends.json").items():
    tx = record["tx"]
    assert tx["txid"] == k
    keys = check_tx(tx)
    proof = record["proof"]
    b = header(record["header"], tx["status"]["block_hash"])
    node, pos = bytes.fromhex(k)[::-1], proof["pos"]
    for sibling in proof["merkle"]:
        other = bytes.fromhex(sibling)[::-1]
        node = digest(other+node if pos%2 else node+other)
        pos //= 2
    assert pos == 0 and node == b[36:68]
    h, index, amount = {"a10b6cb3": (31520, 5, 1000), "17417f61": (32898, 1, 2000)}[k[:8]]
    assert tx["vin"][index]["txid"] == ids[h] and tx["vin"][index]["vout"] == 0
    assert keys[index] == public[h]
    assert sum(o["value"] for o in tx["vout"]) == amount * 10**8
    march.update(i["txid"] for i in tx["vin"])
assert {h for h in focus if ids[h] in march} == {31520, 31748, 32898}
print("Verified three March payments.")

# Bitcoin signed-message digest. See README for the original public text.
message = bytes.fromhex("c4259881ceecf395c853020810dd6d5a6334ace42703f86464d3df58bac6c34e")
signed = set()
with (root/"signatures.csv").open() as source:
    for row in csv.DictReader(source):
        h = int(row["height"])
        sig = base64.b64decode(row["signature"], validate=True)
        assert len(sig) == 65 and 27 <= sig[0] <= 34
        der = encode_dss_signature(int.from_bytes(sig[1:33], "big"), int.from_bytes(sig[33:], "big"))
        verify_signature(public[h], der, message)
        signed.add(h)
assert len(signed) == 145 and signed & focus == {31522, 31747, 32897}
print("Verified 145 message signatures against original public keys.")

later.main()
old, bundle = load("original.json"), load("later.json")
for h, pos in [(32673, 4), (32899, 8)]:
    spend = bundle["transactions"][old[ids[h]]["spend_txid"]]
    assert spend["block_height"] == 978792 and spend["position"] == pos
print("Verified both later spends in the same supplied block. All checks passed.")
