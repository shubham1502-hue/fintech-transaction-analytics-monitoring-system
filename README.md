# Fintech Transaction Monitoring System

Independent synthetic case study on payment-attempt reliability, exposure and diagnostic prioritization. This is a supporting SQL and analytics project, not a live payment system, reconciliation product or claim about actual banks.

## Business decision

Which segment warrants investigation based on failure counts, rates and attempted value? Distinguish concentration of failed attempt value from likelihood of failure. Investigate logs, denominators, retry outcomes and dependency behavior before attributing cause.

## Evidence and reproducibility

- The tracked raw and processed sample each contain 300 synthetic transactions. The generator produces a separate 50,000-row synthetic dataset with intentionally injected patterns.
- The [decision walkthrough](docs/project_walkthrough.md) reports only the tracked sample and its limitations.
- The Python validator checks required fields, unique transaction IDs, status, amounts, timestamps and fraud flags before computing diagnostics.
- SQL examples assume a table called `transactions_clean`. Legacy aliases such as `failed_gmv` denote failed attempt value, not realized GMV, lost revenue or settlement loss.
- [Dashboard preview](dashboard/screenshots/fintech_dashboard_preview.png) illustrates the original analysis; it is not a verified refresh of the tracked sample.

## Run

```sh
python -m pip install -r requirements.txt
python src/dataset_validation.py
python -m unittest discover -s tests -v
sh run_pipeline.sh
```

The first validation reads the checked-in sample. The pipeline generates a fresh synthetic dataset locally and validates it explicitly. Optional MySQL export (`src/python_export.py`) is a separate helper using environment variables, not required for validation. SQL files and the Tableau preview are illustrative assets; this CI does not execute MySQL or Tableau.

## Interpretation

Failed attempt value = sum of amounts on failed attempts. No order-level retry lineage, fees, final settlement status or contribution margin is provided, so no revenue recovery or cash loss can be inferred. Unclassified failure reasons require investigation, not an assumed infrastructure incident. Simulated fraud flags are not confirmed fraud cases or a trained detector.

See [data note](docs/data_note.md), [field guide](docs/data_dictionary.md) and [SQL](sql/). Keep private transaction records and credentials out of public forks.

Related project: [Payments Business Management](https://github.com/shubham1502-hue/payments-business-management) for modeled merchant economics and monthly operating review.
