# Refunds and Failed Transactions

## Refunds
A refund is a negative transaction: money returned by a merchant. The assistant reports "spent" (sum of purchases), "refunds" (money returned) and "net" (spent minus refunds). Budgets and alerts use the net amount of each category.

## Failed transactions
Transactions with an error (for example "Insufficient Balance", "Bad PIN", "Technical Glitch" or "Bad CVV") were declined by the bank and did not move any money. The ingestion pipeline discards them and counts them in the ingestion report as failed_transaction.

## Duplicates
When the same bank export is imported twice, transactions already present are recognized by their identifier and skipped, so totals are never counted twice.
