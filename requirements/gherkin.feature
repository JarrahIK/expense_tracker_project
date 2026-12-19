Feature: Pocket Ledger - personal expense and budget tracker
  As a single user managing my own money in JOD
  I want to record income and expenses, set monthly budgets and see monthly summaries
  So that I know where my money goes

  # Test data convention: "today" is 2026-12-15 (frozen in the automated tests).

  Background:
    Given the application is running with an empty database

  @R01
  Scenario: R01 Add an expense with valid details
    Given the user is on the "Add transaction" form
    When the user submits description "Lunch", amount "12.50", type "expense", category "Food" and date "2026-12-10"
    Then the system saves a transaction of type "expense"
    And the user is redirected to the transaction list
    And the message "Transaction added successfully." is shown
    And the list shows "Lunch" with type "expense"

  @R01
  Scenario: R01 Reject an expense with a missing description
    Given the user is on the "Add transaction" form
    When the user submits description "", amount "12.50", type "expense", category "Food" and date "2026-12-10"
    Then the form is shown again with the message "Description is required."
    And no transaction is saved

  @R02
  Scenario: R02 Add an income transaction
    Given the user is on the "Add transaction" form
    When the user submits description "Salary", amount "250.00", type "income", category "Salary" and date "2026-12-10"
    Then the system saves a transaction of type "income"
    And the message "Transaction added successfully." is shown
    And the list shows "Salary" with type "income"

  @R02
  Scenario: R02 Reject an unknown transaction type
    When the user submits a transaction with type "transfer"
    Then the form is shown again with the message "Transaction type must be income or expense."

  @R03
  Scenario Outline: R03 Validate the transaction amount
    When the user submits a transaction with amount "<amount>"
    Then the amount is <result>

    Examples:
      | amount    | result                                                      |
      | 12.50     | accepted as 12.50                                           |
      | 0.01      | accepted as 0.01                                            |
      | 100000.00 | accepted as 100000.00                                       |
      | 0.00      | rejected with "Amount must be greater than zero."           |
      | 100000.01 | rejected with "Amount cannot exceed 100000.00 JOD."         |
      | 1.234     | rejected with "Amount can have at most two decimal places." |
      | abc       | rejected with "Amount must be numeric."                     |

  @R04
  Scenario Outline: R04 Validate the description
    When the user submits a transaction with description <description>
    Then the description is <result>

    Examples:
      | description         | result                                                       |
      | " Groceries "       | accepted and stored as "Groceries"                           |
      | "A"                 | accepted                                                     |
      | 100 characters      | accepted                                                     |
      | 101 characters      | rejected with "Description must be 100 characters or fewer." |
      | "   " (spaces only) | rejected with "Description is required."                     |

  @R05
  Scenario Outline: R05 Validate the category
    When the user submits a transaction with category "<category>"
    Then the category is <result>

    Examples:
      | category | result                                   |
      | Food     | accepted                                 |
      | Other    | accepted                                 |
      | Travel   | rejected with "Select a valid category." |
      | food     | rejected with "Select a valid category." |

  @R06
  Scenario Outline: R06 Validate the transaction date
    Given today is "2026-12-15"
    When the user submits a transaction dated "<date>"
    Then the date is <result>

    Examples:
      | date       | result                                                    |
      | 2026-12-15 | accepted                                                  |
      | 2026-12-14 | accepted                                                  |
      | 2026-12-16 | rejected with "Future transaction dates are not allowed." |
      | 15/12/2026 | rejected with "Date must use YYYY-MM-DD format."          |
      | 2026-02-29 | rejected with "Date must use YYYY-MM-DD format."          |

  @R07
  Scenario: R07 Show transactions newest first
    Given these transactions exist: "Rent" on "2026-12-01", "Lunch" on "2026-12-10", "Taxi" on "2026-12-05"
    When the user opens the transaction list
    Then the rows appear in the order "Lunch", "Taxi", "Rent"

  @R07
  Scenario: R07 Show an empty-state message
    Given no transactions exist
    When the user opens the transaction list
    Then the message "No transactions yet." is shown

  @R08
  Scenario: R08 Filter transactions by type
    Given income "Salary" on "2026-12-01" and expenses "Lunch" on "2026-12-10" and "Taxi" on "2026-12-11" exist
    When the user filters by type "expense"
    Then only "Taxi" and "Lunch" are listed

  @R09
  Scenario: R09 Filter transactions by category
    Given "Lunch" (Food), "Taxi" (Transport), "Salary" (Salary) and "Dinner" (Food) exist
    When the user filters by category "Food"
    Then only "Dinner" and "Lunch" are listed

  @R10
  Scenario: R10 Filter by an inclusive date range
    Given transactions dated "2026-11-30", "2026-12-01", "2026-12-08" and "2026-12-15" exist
    When the user filters from "2026-12-01" to "2026-12-08"
    Then the transactions dated "2026-12-08" and "2026-12-01" are listed
    And the transactions dated "2026-11-30" and "2026-12-15" are not listed

  @R10
  Scenario: R10 Reject a reversed date range
    When the user filters from "2026-12-15" to "2026-12-01"
    Then the message "Start date must be on or before end date." is shown

  @R11
  Scenario: R11 Edit an existing transaction
    Given transaction 1 "Lunch" with amount "12.50" exists
    When the user changes it to description "Team lunch" and amount "15.00"
    Then the message "Transaction updated successfully." is shown
    And the list shows "Team lunch"

  @R11
  Scenario: R11 Edit a transaction that does not exist
    When the user opens the edit page for transaction 999
    Then the message "Transaction not found." is shown

  @R12
  Scenario: R12 Delete a transaction
    Given transaction 1 "Lunch" exists
    When the user deletes transaction 1
    Then the message "Transaction deleted." is shown
    And the message "No transactions yet." is shown in the list

  @R12
  Scenario: R12 Delete a transaction that does not exist
    When the user deletes transaction 999
    Then the message "Transaction not found." is shown

  @R13
  Scenario: R13 Create a monthly budget
    Given the user is on the "Create budget" form
    When the user submits category "Food", amount "300.00", month "12" and year "2026"
    Then the message "Budget created successfully." is shown
    And the budgets page shows "Food" for "12/2026"

  @R13
  Scenario Outline: R13 Validate the budget period
    When the user submits a budget for month "<month>" and year "<year>"
    Then the budget is <result>

    Examples:
      | month | year | result                                              |
      | 1     | 2000 | created                                             |
      | 12    | 2100 | created                                             |
      | 13    | 2026 | rejected with "Month must be between 1 and 12."     |
      | 12    | 2101 | rejected with "Year must be between 2000 and 2100." |

  @R14
  Scenario Outline: R14 Validate the budget amount
    When the user submits a "Food" budget for 12/2026 with amount "<amount>"
    Then the budget amount is <result>

    Examples:
      | amount    | result                                                      |
      | 0.01      | accepted as 1 cent                                          |
      | 100000.00 | accepted as 10000000 cents                                  |
      | 0.00      | rejected with "Amount must be greater than zero."           |
      | 10.999    | rejected with "Amount can have at most two decimal places." |

  @R15
  Scenario: R15 Reject a duplicate monthly budget
    Given a "Food" budget for 12/2026 exists
    When the user creates another "Food" budget for 12/2026 with amount "500.00"
    Then the message "A budget already exists for this category and month." is shown

  @R15
  Scenario: R15 Allow the same category in another month
    Given a "Food" budget for 12/2026 exists
    When the user creates a "Food" budget for 11/2026
    Then the budget is created

  @R16
  Scenario: R16 Edit a budget
    Given budget 1 "Food" 12/2026 and budget 2 "Transport" 12/2026 exist
    When the user changes budget 2 to amount "450.00"
    Then the message "Budget updated successfully." is shown

  @R16
  Scenario: R16 Reject an edit that creates a duplicate
    Given budget 1 "Food" 12/2026 and budget 2 "Transport" 12/2026 exist
    When the user changes budget 2 to category "Food"
    Then the message "A budget already exists for this category and month." is shown

  @R17
  Scenario: R17 Delete a budget
    Given budget 1 "Food" 12/2026 exists
    When the user deletes budget 1
    Then the message "Budget deleted." is shown
    And the message "No budgets created yet." is shown

  @R17
  Scenario: R17 Delete a budget that does not exist
    When the user deletes budget 999
    Then the message "Budget not found." is shown

  @R18
  Scenario: R18 Calculate monthly income
    Given income of "200" on "2026-11-30", "1000" on "2026-12-01" and "250" on "2026-12-15"
    When the income for 12/2026 is calculated
    Then the result is "1250.00 JOD"

  @R18
  Scenario: R18 Monthly income with no income records
    Given no income exists in 09/2026
    When the income for 09/2026 is calculated
    Then the result is "0.00 JOD"

  @R19
  Scenario: R19 Calculate monthly expenses
    Given expenses of "30" on "2026-11-30", "12.50" on "2026-12-01" and "7.50" on "2026-12-15"
    When the expenses for 12/2026 are calculated
    Then the result is "20.00 JOD"

  @R19
  Scenario: R19 Monthly expenses with no expense records
    Given no expenses exist in 09/2026
    When the expenses for 09/2026 are calculated
    Then the result is "0.00 JOD"

  @R20
  Scenario: R20 Show the monthly summary on the dashboard
    Given income "1000" on "2026-12-01" and an expense "650" on "2026-12-05"
    When the user opens the dashboard for month "12" and year "2026"
    Then the dashboard shows Income "1000.00 JD", Expenses "650.00 JD" and Balance "350.00 JD"

  @R20
  Scenario: R20 Fall back to the current month for an invalid month
    When the user opens the dashboard with month "13" and year "2026"
    Then the message "Month must be between 1 and 12. Showing the current month instead." is shown
    And the summary for 12/2026 is displayed
