# Budget Alerts and Thresholds

## Alert levels
The assistant compares the spending of each category with its monthly limit:
- ok: below 80% of the limit;
- warning: between 80% and 100% of the limit;
- exceeded: 100% of the limit or more;
- at_risk: still below 80%, but at the current pace the category will exceed its limit by the end of the month;
- unbudgeted: money spent in a category that has no limit.

## Projection
For the month in progress the projection is the spending so far divided by the fraction of the month elapsed. Early in the month the projection is unstable: one large purchase can trigger an at_risk alert.

## What to do with an alert
For a warning, slow down spending in that category for the rest of the month. For an exceeded limit, check the largest purchases of the category, and either move money from another category or raise the limit next month if it was unrealistic.
