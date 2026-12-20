"""15장: 시험 장부(spec/ledger.jsonl)를 줄마다 읽어 장부 크기 N 의 흐름을 정리하고,
장부에 적힌 봉인 지문을 지금 폴더의 파일에서 다시 계산해 맞춰 본다.
"""
import hashlib
import json
import os
import sys
from pathlib import Path

if "ETF_BOOK" not in os.environ:
    print("ETF_BOOK(책 시험 폴더)이 없다. 시험 폴더가 없으면 ch15/out/ 의 출력 파일을 읽으면 된다.")
    sys.exit(2)
BOOK = Path(os.environ["ETF_BOOK"])
rows = [json.loads(line) for line in (BOOK / "spec" / "ledger.jsonl").read_text(encoding="utf-8").splitlines() if line.strip()]

print("== 1. 장부 줄(seq)마다 사건과 결과 열람 여부")
for r in rows:
    n = r.get("N") or r.get("N_total") or r.get("N_after") or ""
    seen = {True: "결과 본 뒤", False: "결과 보기 전"}.get(r.get("results_seen"), "")
    print(f"{r['seq']:>2} {r['utc'][:16]}  {r['event']:<38} {str(n):>4}  {seen}")

print("\n== 2. 장부 크기 N 의 흐름")
spec_v2 = json.loads((BOOK / "spec" / "spec_v2.json").read_text(encoding="utf-8"))
steps = [("첫 봉인(seq 1)", rows[0]["N"]),
         ("단기 매매 주머니 추가(seq 6)", rows[5]["N_total"]),
         ("두 번째 설계 등록(seq 11)", rows[10]["N_total"]),
         ("제2부 추가 등록(seq 18)", rows[17]["N_after"])]
for label, n in steps:
    print(f"{label:<26} N = {n}")
print("spec_v2.json 의 trials:", spec_v2["trials"])
print("설계 구간 채점 수(seq 3):", rows[2]["runs"], "/ 보류 구간 채점 수(seq 4):", rows[3]["scored"])


def sha(path, k=16):
    return hashlib.sha256(path.read_bytes()).hexdigest()[:k]


print("\n== 3. 봉인 지문 대조(파일 바이트의 sha256)")
checks = [("spec_v1.json", "spec/spec_v1.json", rows[0]["spec_sha256_16"]),
          ("spec_v2.json", "spec/spec_v2.json", rows[10]["spec_sha256_16"]),
          ("fees_1114.json", "spec/fees_1114.json", rows[12]["fees_sha"]),
          ("fees_1114b.json", "spec/fees_1114b.json", rows[14]["fees_sha"]),
          ("engine_v2.py", "sim/engine_v2.py", rows[13]["engine_sha16"])]
for label, rel, want in checks:
    got = sha(BOOK / rel)
    print(f"{label:<16} 장부 {want}  지금 {got}  {'같음' if got == want else '다름'}")
v5 = BOOK / "spec" / "spec_v5_ko.json"
want = rows[17]["sha256"]
got = sha(v5, 64)
lf = hashlib.sha256(v5.read_bytes().replace(b"\r\n", b"\n")).hexdigest()   # 줄 끝을 LF 로 바꾼 글자
print(f"{'spec_v5_ko.json':<16} 장부 {want[:16]}… 지금 {got[:16]}…  {'같음' if got == want else '다름'}")
print(f"{'  줄 끝 LF 로':<16} 장부 {want[:16]}… 지금 {lf[:16]}…  {'같음' if lf == want else '다름'}")
print("  파일의 CRLF 줄 수:", v5.read_bytes().count(b"\r\n"))
print("spec_v5_ko.sha256 파일:", (BOOK / "spec" / "spec_v5_ko.sha256").read_text(encoding="utf-8").strip()[:16] + "…")

print("\n== 4. 지문은 한 글자에도 바뀐다")
raw = (BOOK / "spec" / "spec_v2.json").read_bytes()
print("원본      ", hashlib.sha256(raw).hexdigest()[:16])
print("끝에 공백 ", hashlib.sha256(raw + b" ").hexdigest()[:16])
print("0.001->0.002", hashlib.sha256(raw.replace(b'"cost_one_way": 0.001', b'"cost_one_way": 0.002')).hexdigest()[:16])
