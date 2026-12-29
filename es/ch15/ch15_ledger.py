"""Capítulo 15: lee el libro de registro (spec/ledger.jsonl) línea por línea, sigue el número de pruebas N y recalcula las
huellas selladas anotadas en él a partir de los archivos que hay hoy en la carpeta.
"""
import hashlib
import json
import os
import sys
from pathlib import Path

if "ETF_BOOK" not in os.environ:
    print("ETF_BOOK (carpeta de pruebas del libro) no está definida. Sin ella, lea la salida guardada en ch15/out/.")
    sys.exit(2)
BOOK = Path(os.environ["ETF_BOOK"])
rows = [json.loads(line) for line in (BOOK / "spec" / "ledger.jsonl").read_text(encoding="utf-8").splitlines() if line.strip()]

print("== 1. Evento y marca de vista de resultados en cada línea (seq)")
for r in rows:
    n = r.get("N") or r.get("N_total") or r.get("N_after") or ""
    seen = {True: "tras resultados", False: "antes de resultados"}.get(r.get("results_seen"), "")
    print(f"{r['seq']:>2} {r['utc'][:16]}  {r['event']:<38} {str(n):>4}  {seen}")

print("\n== 2. Cómo creció el número de pruebas N")
spec_v2 = json.loads((BOOK / "spec" / "spec_v2.json").read_text(encoding="utf-8"))
steps = [("primer sello (seq 1)", rows[0]["N"]),
         ("bolsillo de corto plazo (seq 6)", rows[5]["N_total"]),
         ("segundo diseño registrado (seq 11)", rows[10]["N_total"]),
         ("adición de la Parte 2 (seq 18)", rows[17]["N_after"])]
for label, n in steps:
    print(f"{label:<36} N = {n}")
print("pruebas en spec_v2.json:", spec_v2["trials"])
print("calificadas en diseño (seq 3):", rows[2]["runs"], "/ calificadas en reserva (seq 4):", rows[3]["scored"])


def sha(path, k=16):
    return hashlib.sha256(path.read_bytes()).hexdigest()[:k]


print("\n== 3. Huellas selladas (sha256 de los bytes del archivo)")
checks = [("spec_v1.json", "spec/spec_v1.json", rows[0]["spec_sha256_16"]),
          ("spec_v2.json", "spec/spec_v2.json", rows[10]["spec_sha256_16"]),
          ("fees_1114.json", "spec/fees_1114.json", rows[12]["fees_sha"]),
          ("fees_1114b.json", "spec/fees_1114b.json", rows[14]["fees_sha"]),
          ("engine_v2.py", "sim/engine_v2.py", rows[13]["engine_sha16"])]
for label, rel, want in checks:
    got = sha(BOOK / rel)
    print(f"{label:<16} registro {want}  hoy {got}  {'igual' if got == want else 'difiere'}")
v5 = BOOK / "spec" / "spec_v5_ko.json"
want = rows[17]["sha256"]
got = sha(v5, 64)
lf = hashlib.sha256(v5.read_bytes().replace(b"\r\n", b"\n")).hexdigest()   # texto con los fines de línea convertidos a LF
print(f"{'spec_v5_ko.json':<16} registro {want[:16]}… hoy {got[:16]}…  {'igual' if got == want else 'difiere'}")
print(f"{'  con fines LF':<16} registro {want[:16]}… hoy {lf[:16]}…  {'igual' if lf == want else 'difiere'}")
print("  líneas CRLF en el archivo:", v5.read_bytes().count(b"\r\n"))
print("archivo spec_v5_ko.sha256:", (BOOK / "spec" / "spec_v5_ko.sha256").read_text(encoding="utf-8").strip()[:16] + "…")

print("\n== 4. Un carácter cambia la huella")
raw = (BOOK / "spec" / "spec_v2.json").read_bytes()
print("original       ", hashlib.sha256(raw).hexdigest()[:16])
print("espacio al final", hashlib.sha256(raw + b" ").hexdigest()[:16])
print("0.001->0.002   ", hashlib.sha256(raw.replace(b'"cost_one_way": 0.001', b'"cost_one_way": 0.002')).hexdigest()[:16])
