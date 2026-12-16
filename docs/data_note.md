# Data note

All records are synthetic. The tracked raw and processed CSVs each contain 300 sample transactions. The generator separately creates 50,000 attempts across a simulated month. It injects peak-hour, merchant and bank-specific failure probabilities; bank names are scenario labels, not evidence about real institutions. Fraud flags are randomly simulated.

An empty or UNKNOWN failure reason means unclassified, not a confirmed system error. No payment retry lineage, settlement record, fee schedule or actual loss is available. Failed attempt value must not be interpreted as lost revenue or unsettled cash.

The generator seeds Python and NumPy random sources; regenerated data need not reproduce historical sample rows. The tracked sample is the reference for published findings. The dashboard preview may use a different synthetic dataset.

## How to compare the samples

Join the tracked raw and processed files one-to-one by transaction ID. All 300 keys and their business fields agree. Processing time differs by at most 0.00501 ms. Seven values differ from simply rounding the raw duration to two decimals. Treat this as a measured tolerance, without assuming a particular export process.

In a Python 3.12 reproduction, drawing 300 rows with random state 42 from the new 50,000-row file recovered the same ordered IDs. All 300 user IDs differed from the tracked rows at those keys. The generator reuses positional identifiers. Keep the snapshots separate, and never infer retries from matching identifiers across runs.

The [current summary](../dashboard/sample_summary.svg) uses the tracked processed sample. Run `python -m src.sample_evidence` to refresh it. The legacy screenshot has no verified link to this sample.

The optional sample writer draws once from the raw file and looks up matching processed rows. It rejects missing or duplicate IDs and disagreement in business fields before writing either file. Only use it to deliberately replace both fixtures from one synthetic run. Rebuild the summary and update the published reference values together.
