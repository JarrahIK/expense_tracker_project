# Functional Requirements – Personal Expense & Budget Tracker

## Product scope
A single-user web application that records income and expenses, manages monthly category budgets, and displays monthly summaries. Currency is JOD. No authentication, payment processing, bank integration, or external APIs are included.

## Shared business rules
- Monetary values must be greater than 0 and no greater than 100,000.00 JOD.
- Monetary values support at most two decimal places.
- Descriptions contain 1–100 non-whitespace characters.
- Categories are: Food, Transport, Housing, Utilities, Health, Shopping, Entertainment, Education, Salary, Other.
- Transaction types are income and expense.
- Transaction dates must be valid calendar dates and cannot be in the future.
- Budget months are 1–12; years are 2000–2100.
- A budget is unique for a category, month, and year.
- Date range filtering includes both endpoints; the start date must not be after the end date.

## R01 – Add an expense
Given the user supplies a valid description, amount, category, and date and selects expense, when the transaction is submitted, then the system stores it as an expense and displays it in the transaction list.

## R02 – Add an income transaction
Given the user supplies valid transaction details and selects income, when the transaction is submitted, then the system stores it as income and displays it in the transaction list.

## R03 – Validate transaction amount
Given a transaction form is submitted, when the amount is missing, non-numeric, non-finite, zero, negative, above 100,000.00, or has more than two decimal places, then the system rejects it with a validation message.

## R04 – Validate description
Given a transaction form is submitted, when the description is empty, whitespace-only, or longer than 100 characters, then the system rejects it; otherwise it trims surrounding whitespace and accepts 1–100 characters.

## R05 – Validate transaction category
Given a transaction is submitted, when its category is not one of the predefined categories, then the system rejects it.

## R06 – Validate transaction date
Given a transaction is submitted, when its date is missing, malformed, or in the future, then the system rejects it; otherwise it accepts a valid date on or before today.

## R07 – Display transactions
Given transactions exist, when the user opens the transactions page, then the system displays transactions ordered by date descending; when none exist, it displays an empty-state message.

## R08 – Filter transactions by type
Given transactions of different types exist, when the user selects income or expense, then only transactions of the selected type are displayed.

## R09 – Filter transactions by category
Given transactions in different categories exist, when the user selects a valid category, then only transactions in that category are displayed.

## R10 – Filter transactions by date range
Given transactions exist, when the user supplies a start date and/or end date, then the system returns transactions within the supplied inclusive date boundaries. A malformed date or a start date after the end date is rejected with a validation message.

## R11 – Edit a transaction
Given a transaction exists, when the user submits valid replacement details, then the system updates that transaction; if the ID does not exist, the system reports that it was not found.

## R12 – Delete a transaction
Given a transaction exists, when the user requests deletion, then the system deletes it; if the ID does not exist, the system reports that it was not found.

## R13 – Create a monthly budget
Given a valid category, positive amount, month, and year, when the budget is submitted, then the system stores the budget.

## R14 – Validate budget amount
Given a budget is submitted, when its amount is missing, non-numeric, non-finite, zero, negative, above 100,000.00, or has more than two decimal places, then the system rejects it.

## R15 – Prevent duplicate budgets
Given a budget exists for a category and month, when another budget is submitted for the same category and month, then the system rejects the duplicate; a different category or month is allowed.

## R16 – Edit a budget
Given a budget exists, when the user submits valid replacement details, then the system updates it; otherwise it reports that the budget was not found.

## R17 – Delete a budget
Given a budget exists, when the user requests deletion, then the system deletes it; otherwise it reports that the budget was not found.

## R18 – Calculate monthly income
Given income transactions exist in a selected month, when the monthly summary is generated, then the system returns their total; if none exist, it returns zero.

## R19 – Calculate monthly expenses
Given expense transactions exist in a selected month, when the monthly summary is generated, then the system returns their total; if none exist, it returns zero.

## R20 – Generate monthly financial summary
Given income and expense transactions exist in a selected month, when the dashboard summary is generated, then the system displays total income, total expenses, and balance (income minus expenses). If the requested month or year is invalid, the system shows a validation message and displays the current month instead.
