# Fintech Transaction Monitoring System

Independent synthetic case study on payment-attempt reliability, exposure and diagnostic prioritization. This is a supporting SQL and analytics project, not a live payment system, reconciliation product or claim about actual banks.

## Business decision

Which segment warrants investigation based on failure counts, rates and attempted value? Distinguish concentration of failed attempt value from likelihood of failure. Investigate logs, denominators, retry outcomes and dependency behavior before attributing cause.

## Sample decision

![Synthetic payment sample with failure counts, method rates and failed attempt values](dashboard/sample_summary.svg)

The tracked data contains 45 failures across 300 attempts (15.0%), totaling INR 178,777 in failed attempts. Cards account for 17 of 94 attempts failing (18.1%) and INR 70,548 of that value. Start with a review of card failure codes and retry outcomes. Check whether the gap persists in a larger cohort before changing routing. Ten failures across all methods have no classified reason.

## Evidence and reproducibility

- The tracked raw and processed sample each contain 300 synthetic transactions. The raw and processed files share the same attempt IDs and business fields. The 50,000-row generator is a separate scenario. Matching ID strings across the two scenarios do not establish transaction identity.
- The [decision walkthrough](docs/project_walkthrough.md) reports only the tracked sample and its limitations.
- The Python validator checks required fields, unique transaction IDs, status, amounts, timestamps and fraud flags before computing diagnostics.
- SQL examples assume a table called `transactions_clean`. Legacy aliases such as `failed_gmv` denote failed attempt value, not realized GMV, lost revenue or settlement loss.
- [Dashboard preview](dashboard/screenshots/fintech_dashboard_preview.png) illustrates the original analysis; it is not a verified refresh of the tracked sample.

## Run

```sh
python -m pip install -r requirements.txt
python src/dataset_validation.py
python -m src.sample_evidence
python -m unittest discover -s tests -v
sh run_pipeline.sh
```

The first validation reads the checked-in sample. The pipeline generates a fresh synthetic dataset locally and validates it explicitly. Optional MySQL export (`src/python_export.py`) is a separate helper using environment variables, not required for validation. The unit suite executes all 17 SELECT statements using in-memory SQLite with a local HOUR function. It checks key totals against Python. This covers the sample queries, without validating native MySQL behavior or refreshing Tableau. The SVG above is generated directly from the processed CSV.

## Interpretation

Failed attempt value = sum of amounts on failed attempts. No order-level retry lineage, fees, final settlement status or contribution margin is provided, so no revenue recovery or cash loss can be inferred. Unclassified failure reasons require investigation, not an assumed infrastructure incident. Simulated fraud flags are not confirmed fraud cases or a trained detector.

See [data note](docs/data_note.md), [field guide](docs/data_dictionary.md) and [SQL](sql/). Keep private transaction records and credentials out of public forks.

Related project: [Payments Business Management](https://github.com/shubham1502-hue/payments-business-management) for modeled merchant economics and monthly operating review.
