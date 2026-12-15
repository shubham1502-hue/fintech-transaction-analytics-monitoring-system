# Data note

All records are synthetic. The tracked raw and processed CSVs each contain 300 sample transactions. The generator separately creates 50,000 attempts across a simulated month. It injects peak-hour, merchant and bank-specific failure probabilities; bank names are scenario labels, not evidence about real institutions. Fraud flags are randomly simulated.

An empty or UNKNOWN failure reason means unclassified, not a confirmed system error. No payment retry lineage, settlement record, fee schedule or actual loss is available. Failed attempt value must not be interpreted as lost revenue or unsettled cash.

The generator seeds Python and NumPy random sources; regenerated data need not reproduce historical sample rows. The tracked sample is the reference for published findings. The dashboard preview may use a different synthetic dataset.
