"""Runs the validation cases and writes validation-results.csv and validation-evidence.txt."""
import csv, hashlib, subprocess, sys, tempfile
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
results, evidence = [], []

def run(source, out):
    p = subprocess.run([sys.executable, str(HERE / "clean_transactions.py"), str(source), str(out)],
                       capture_output=True, text=True)
    return p.returncode, (p.stdout + p.stderr).strip()

def rows(path):
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))

def record(tid, case, expected, observed, ok, detail):
    results.append([tid, case, expected, observed, "PASS" if ok else "FAIL", f"validation-evidence.txt [{tid}]"])
    evidence.append(f"[{tid}] {case}\n{detail}\n")

raw = HERE / "retail-sales-raw.csv"
digest = lambda: hashlib.sha256(raw.read_bytes()).hexdigest()
before = digest()

with tempfile.TemporaryDirectory() as tmp:
    tmp = Path(tmp)
    code, text = run(raw, tmp / "a")
    c, d, q = (rows(tmp / "a" / n) for n in ("retail-sales-clean.csv", "duplicate-rows.csv", "quarantined-rows.csv"))
    total = len(c) + len(d) + len(q)
    record("T01", "Normal input", "Exit 0; 525 rows reconcile; 25 exact duplicates removed",
           f"Exit {code}; {len(c)}+{len(d)}+{len(q)}={total}", code == 0 and total == 525 and len(d) == 25, text)

    empty = tmp / "empty.csv"; empty.write_text("")
    header = tmp / "header.csv"; header.write_text(raw.read_text().splitlines()[0] + "\n")
    cases = [run(p, tmp / "b") for p in (empty, header, tmp / "absent.csv")]
    record("T02", "Missing or empty input", "Empty, header-only and absent files each fail; no output written",
           f"Exit codes {[x[0] for x in cases]}; output created: {(tmp / 'b').exists()}",
           all(x[0] != 0 for x in cases) and not (tmp / "b").exists(), "\n".join(x[1] for x in cases))

    code, text = run(HERE / "synthetic-test-input.csv", tmp / "c")
    good = rows(tmp / "c" / "retail-sales-clean.csv")
    bad = rows(tmp / "c" / "quarantined-rows.csv")
    reasons = {r["order_id"]: r["reason"] for r in bad}
    want = {"TEST-02": "invalid_date", "TEST-03": "missing_unit_price",
            "TEST-04": "invalid_quantity", "TEST-05": "conflicting_order_id"}
    record("T03", "Constraint violation (synthetic data)",
           "TEST-01 accepted; bad date, missing price, negative quantity, conflicting ID quarantined",
           f"Accepted {[r['order_id'] for r in good]}; quarantined {reasons}",
           reasons == want and [r["order_id"] for r in good] == ["TEST-01"] and len(bad) == 5, text)

    ids = [r["order_id"] for r in c]
    record("T04", "Clean output integrity", "Unique IDs; no blank prices; no invalid dates; returned revenue is 0",
           f"{len(ids)} rows, {len(set(ids))} unique IDs; categories {sorted(Counter(r['category'] for r in c))}",
           len(ids) == len(set(ids)) and all(r["unit_price"] and r["date"] != "invalid-date" for r in c)
           and all(float(r["revenue"]) == (0 if r["returned"] == "1" else int(r["quantity"]) * float(r["unit_price"])) for r in c),
           "Every clean row checked individually.")

record("T05", "Raw data unchanged", "Same SHA-256 before and after", "Match" if before == digest() else "Differ",
       before == digest(), f"SHA-256: {before}")

with open(HERE / "validation-results.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["test_id", "test_case", "expected", "observed", "pass_fail", "evidence"])
    w.writerows(results)
(HERE / "validation-evidence.txt").write_text("\n".join(evidence))
for r in results:
    print(r[0], r[4], r[3])
