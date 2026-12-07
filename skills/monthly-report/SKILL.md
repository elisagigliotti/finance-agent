---
name: monthly-report
description: Build a complete report of one month (totals, top categories, budget alerts, comparison with the previous month). Use when the user asks for a monthly report, recap or overview.
---
# Steps
1. Call get_summary with start/end = first and last day of the month, group_by = "category".
2. Call get_summary for the PREVIOUS month with group_by = null, to compare the net total.
3. Call get_budget for the month. If limits exist, call check_alerts for the month.
4. Call get_top_expenses for the month with n = 3.
5. Write the report in this order, using only numbers returned by the tools:
   - net spending of the month and of the previous month (say which is higher, do not compute the difference);
   - the 3 categories with the largest share (amount and share_pct);
   - alerts: exceeded categories first, then warnings; if there is no budget, suggest creating one;
   - the 3 largest purchases with date.
6. End with one practical suggestion about the category with the largest share.
