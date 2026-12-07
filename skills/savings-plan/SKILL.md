---
name: savings-plan
description: Define a savings goal and check whether it is realistic. Use when the user wants to save for something, or asks if a goal is reachable.
---
# Steps
1. Make sure you know name, target amount and deadline (YYYY-MM-DD). Ask only for what is missing.
2. Call create_savings_goal (the system asks the user to confirm). If it already exists, call savings_progress instead.
3. Read status:
   - on_track: say the estimated_completion_month and required_per_month;
   - behind or not_reachable_at_current_pace: say required_per_month and avg_monthly_surplus_last_3m, then
     call get_summary for the last 3 full months with group_by = "category" and name the 2 categories with
     the largest share as the first places to cut.
4. Optionally call compare_with_peers and mention categories where the user spends more than similar users.
5. Suggest a concrete next step (e.g. "set a budget for next month with budget-setup").
Use only numbers returned by the tools.
