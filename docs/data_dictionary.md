# Data dictionary

One row per simulated payment attempt.

| Field | Definition |
| --- | --- |
| transaction_id | Unique attempt ID |
| user_id | Synthetic user identifier |
| merchant_id | Synthetic merchant identifier |
| amount | Attempted payment amount in INR |
| status | SUCCESS or FAILED |
| failure_reason | Scenario reason; missing means unclassified |
| payment_method | Synthetic payment method label |
| issuing_bank | Synthetic issuer label |
| timestamp | Simulated local timestamp, no timezone supplied |
| processing_time_ms | Simulated nonnegative processing duration |
| is_fraud | Binary simulated flag, not confirmed fraud |

Failure rate = failed attempts / all attempts. Failed attempt value = sum of failed amounts. Legacy SQL GMV aliases are attempted value, not realized revenue. Risk heuristics identify review candidates only.
