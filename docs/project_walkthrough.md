# Synthetic transaction diagnostics: decision walkthrough

The checked-in raw sample contains 300 unique payment attempts, 45 failures (15.00%), and INR 178,777 failed attempt value. Ten failed attempts have unclassified reasons (22.22% of failures). The 19:00–22:59 window has 12 failures across 51 attempts (23.53%), versus 15.00% overall.

## Decision

Investigate the peak-window scenario first as a diagnostic hypothesis, checking transaction mix, provider response codes, retry lineage and volume. The generator intentionally injects failure patterns, so these observations do not establish external root causes or actual bank performance.

Failed attempt value is not revenue loss. Quantifying commercial exposure would require identifying final successful retries, realized payment fees, lost orders and contribution margin. Fraud flags are simulated; repeated high-value activity is a review signal, not a fraud determination.

Use the Python validator to reproduce this sample. The SQL and dashboard preview illustrate exploratory methods but are not independently executed or refreshed by this project's CI.
