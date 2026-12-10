import csv
from pathlib import Path

REQUIRED_FIELDS = ["run_id", "stage", "status", "duration_seconds", "version"]
ALLOWED_STAGES = {"received", "processing", "shipped", "complete"}
ALLOWED_STATUSES = {"pending", "open", "closed"}

def validate_csv(input_path: str, output_path: str = None):
    path = Path(input_path)
    if not path.exists() or path.stat().st_size == 0:
        return False, ["File is missing or completely empty."], []

    errors = []
    valid_rows = []

    with path.open(mode="r", encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        if reader.fieldnames != REQUIRED_FIELDS:
            return False, [f"Schema mismatch. Expected {REQUIRED_FIELDS}, got {reader.fieldnames}"], []

        rows = list(reader)
        if not rows:
            return False, ["CSV contains header only; zero data records found."], []

        for idx, row in enumerate(rows, start=2):
            run_id = (row.get("run_id") or "").strip()
            stage = (row.get("stage") or "").strip()
            status = (row.get("status") or "").strip()
            duration_raw = (row.get("duration_seconds") or "").strip()
            version = (row.get("version") or "").strip()

            if not all([run_id, stage, status, duration_raw, version]):
                errors.append(f"Row {idx} ({run_id or 'NO_ID'}): Missing required field value (no silent replacement).")
                continue

            if not run_id.startswith("RUN-"):
                errors.append(f"Row {idx} ({run_id}): Invalid run_id format.")
            if stage not in ALLOWED_STAGES:
                errors.append(f"Row {idx} ({run_id}): Invalid stage '{stage}'.")
            if status not in ALLOWED_STATUSES:
                errors.append(f"Row {idx} ({run_id}): Invalid status '{status}'.")
            try:
                duration = int(duration_raw)
                if duration <= 0:
                    errors.append(f"Row {idx} ({run_id}): Constraint violation duration_seconds={duration} (must be > 0).")
            except ValueError:
                errors.append(f"Row {idx} ({run_id}): duration_seconds '{duration_raw}' is not an integer.")
            if not version.startswith("Version "):
                errors.append(f"Row {idx} ({run_id}): Invalid version format '{version}'.")

            if not any(f"Row {idx} " in e for e in errors):
                valid_rows.append(row)

    if errors:
        return False, errors, valid_rows

    if output_path:
        out = Path(output_path)
        out.parent.mkdir(parents=True, exist_ok=True)
        with out.open(mode="w", encoding="utf-8", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=REQUIRED_FIELDS)
            writer.writeheader()
            writer.writerows(valid_rows)

    return True, [], valid_rows

if __name__ == "__main__":
    test_cases = [
        ("T01 - Normal Input", "data/raw/practice-data.csv", "data/processed/validated-output.csv"),
        ("T02 - Missing/Empty Input", "data/raw/synthetic-missing-input.csv", None),
        ("T03 - Constraint Violation", "data/raw/synthetic-constraint-violation.csv", None),
    ]
    print("=== SWYNEX DELIVERY PIPELINE VALIDATION RUN ===")
    for name, inp, out in test_cases:
        passed, errs, valid = validate_csv(inp, out)
        state = "PASS (Accepted)" if passed else "REJECTED (Caught as Expected)"
        print(f"\n[{name}] Input: {inp}")
        print(f"Status: {state} | Valid Rows: {len(valid)} | Errors: {len(errs)}")
        for e in errs:
            print(f"  -> {e}")
