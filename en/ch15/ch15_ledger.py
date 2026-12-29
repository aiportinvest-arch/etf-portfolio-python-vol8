"""Chapter 15: read the test ledger (spec/ledger.jsonl) line by line, trace the trial count N, and recompute the sealed
fingerprints written in the ledger from the files now in the folder.
"""
import hashlib
import json
import os
import sys
from pathlib import Path

if "ETF_BOOK" not in os.environ:
    print("ETF_BOOK (book test folder) is not set. Without the folder, read the saved output in ch15/out/.")
    sys.exit(2)
BOOK = Path(os.environ["ETF_BOOK"])
rows = [json.loads(line) for line in (BOOK / "spec" / "ledger.jsonl").read_text(encoding="utf-8").splitlines() if line.strip()]

print("== 1. Event and result-viewing flag for each ledger line (seq)")
for r in rows:
    n = r.get("N") or r.get("N_total") or r.get("N_after") or ""
    seen = {True: "after results", False: "before results"}.get(r.get("results_seen"), "")
    print(f"{r['seq']:>2} {r['utc'][:16]}  {r['event']:<38} {str(n):>4}  {seen}")

print("\n== 2. How the trial count N grew")
spec_v2 = json.loads((BOOK / "spec" / "spec_v2.json").read_text(encoding="utf-8"))
steps = [("first seal (seq 1)", rows[0]["N"]),
         ("short-term pocket added (seq 6)", rows[5]["N_total"]),
         ("second design registered (seq 11)", rows[10]["N_total"]),
         ("Part 2 addition registered (seq 18)", rows[17]["N_after"])]
for label, n in steps:
    print(f"{label:<36} N = {n}")
print("trials in spec_v2.json:", spec_v2["trials"])
print("scored on design span (seq 3):", rows[2]["runs"], "/ scored on holdout span (seq 4):", rows[3]["scored"])


def sha(path, k=16):
    return hashlib.sha256(path.read_bytes()).hexdigest()[:k]


print("\n== 3. Sealed fingerprints (sha256 of the file bytes)")
checks = [("spec_v1.json", "spec/spec_v1.json", rows[0]["spec_sha256_16"]),
          ("spec_v2.json", "spec/spec_v2.json", rows[10]["spec_sha256_16"]),
          ("fees_1114.json", "spec/fees_1114.json", rows[12]["fees_sha"]),
          ("fees_1114b.json", "spec/fees_1114b.json", rows[14]["fees_sha"]),
          ("engine_v2.py", "sim/engine_v2.py", rows[13]["engine_sha16"])]
for label, rel, want in checks:
    got = sha(BOOK / rel)
    print(f"{label:<16} ledger {want}  now {got}  {'same' if got == want else 'differs'}")
v5 = BOOK / "spec" / "spec_v5_ko.json"
want = rows[17]["sha256"]
got = sha(v5, 64)
lf = hashlib.sha256(v5.read_bytes().replace(b"\r\n", b"\n")).hexdigest()   # text with line ends turned into LF
print(f"{'spec_v5_ko.json':<16} ledger {want[:16]}… now {got[:16]}…  {'same' if got == want else 'differs'}")
print(f"{'  with LF ends':<16} ledger {want[:16]}… now {lf[:16]}…  {'same' if lf == want else 'differs'}")
print("  CRLF lines in the file:", v5.read_bytes().count(b"\r\n"))
print("spec_v5_ko.sha256 file:", (BOOK / "spec" / "spec_v5_ko.sha256").read_text(encoding="utf-8").strip()[:16] + "…")

print("\n== 4. One character changes the fingerprint")
raw = (BOOK / "spec" / "spec_v2.json").read_bytes()
print("original    ", hashlib.sha256(raw).hexdigest()[:16])
print("space at end", hashlib.sha256(raw + b" ").hexdigest()[:16])
print("0.001->0.002", hashlib.sha256(raw.replace(b'"cost_one_way": 0.001', b'"cost_one_way": 0.002')).hexdigest()[:16])
