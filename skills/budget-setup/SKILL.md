---
name: budget-setup
description: Guide the user to create and save a monthly budget. Use when the user wants to set, plan or change a budget.
---
# Steps
1. If the user did not choose a strategy, call partition_budget three times ("50/30/20", "historical", "peers") and present, for each, total_budget and savings_target. Ask which one to use.
2. With the chosen strategy, show the limits of the 5 largest categories (from allocations).
3. If the user wants changes ("give 100 more to dining"), apply them only to the categories mentioned, keeping the other limits as returned by partition_budget.
4. Call set_budget with month = the month the user wants (default: next month), limits = {category: limit} for ALL categories, strategy = the chosen strategy. The system asks the user to confirm.
5. Confirm what was saved using the total returned by set_budget.
Never invent limits: every limit comes from partition_budget or from the user.
