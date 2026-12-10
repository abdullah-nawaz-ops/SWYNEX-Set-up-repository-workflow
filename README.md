# SWYNEX — Set Up Repository Workflow (Delivery Pipeline)

Implements a structured Git branching workflow, protected release path, reproducible validation gate, and documented data handling rules for **SWYNEX DevOps Internship — Task 01**.

## 1. Workflow Diagram

```mermaid
flowchart LR
    A[Raw Synthetic Inputs] --> B[feature/delivery-pipeline-workflow]
    B --> C{Validation Gate}
    C -->|T01: 24 Valid Rows| D[data/processed/validated-output.csv]
    C -->|T02: Missing Field| E[Explicit Rejection]
    C -->|T03: Constraint Violation| E
    D --> F[develop]
    F --> G[Pull Request + Evidence]
    G --> H[(Protected main)]
```

## 2. Branching & Structure
- **`main`**: Protected release path (PR required).
- **`develop`**: Integration verification branch.
- **`feature/delivery-pipeline-workflow`**: Development & validation branch.
- **`data/raw/`**: Immutable supplied inputs (`practice-data.csv`, `data-dictionary.csv`, `mock-input.json`, `validation-template.csv`) + labeled synthetic edge cases.
- **`data/processed/validated-output.csv`**: Clean validated output (24 records).
- **`scripts/validate_pipeline.py`**: Schema & constraint validator.
- **`docs/validation-results.csv` & `docs/evidence/validation-run.log`**: Test matrix & CLI proof.

## 3. Assumptions & Decisions
1. **Raw Immutability**: Original files in `data/raw/` are never modified.
2. **No Silent Replacement**: Missing values (e.g., empty `duration_seconds` in T02) are explicitly rejected rather than replaced with `0`.
3. **Synthetic Data Only**: Only supplied practice data and labeled `synthetic-*.csv` files are used; zero credentials or PII.

## 4. Reproduce
```bash
python3 scripts/validate_pipeline.py
```

## 5. Limitations
- Validation runs locally before Pull Request creation; automated GitHub Actions CI is planned for Task 02.
