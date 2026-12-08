Feature: Personal Expense and Budget Tracker

  Scenario: R01 Add an expense
    Given the user is on the transaction form
    When the user submits a valid expense transaction
    Then the expense is saved and appears in the transaction list

  Scenario: R02 Add an income transaction
    Given the user is on the transaction form
    When the user submits a valid income transaction
    Then the income is saved and appears in the transaction list

  Scenario: R03 Reject an invalid amount
    Given the user is submitting a transaction
    When the amount is zero, negative, non-numeric, too precise, or above the maximum
    Then the system rejects the transaction

  Scenario: R04 Validate description
    Given the user is submitting a transaction
    When the description is blank or longer than 100 characters
    Then the system rejects the transaction

  Scenario: R05 Validate category
    Given the user is submitting a transaction
    When the category is not predefined
    Then the system rejects the transaction

  Scenario: R06 Validate date
    Given the user is submitting a transaction
    When the date is invalid or in the future
    Then the system rejects the transaction

  Scenario: R07 Display transactions
    Given transactions exist
    When the user opens the transaction list
    Then transactions are displayed in descending date order

  Scenario: R08 Filter by type
    Given income and expense transactions exist
    When the user filters by one transaction type
    Then only transactions of that type are displayed

  Scenario: R09 Filter by category
    Given transactions in multiple categories exist
    When the user selects a category
    Then only matching transactions are displayed

  Scenario: R10 Filter by date range
    Given transactions exist on multiple dates
    When the user supplies a date range
    Then matching transactions within inclusive boundaries are displayed

  Scenario: R11 Edit a transaction
    Given a transaction exists
    When the user submits valid updated details
    Then the transaction is updated

  Scenario: R12 Delete a transaction
    Given a transaction exists
    When the user deletes it
    Then the transaction is removed

  Scenario: R13 Create a budget
    Given valid budget details are supplied
    When the user submits the budget
    Then the budget is saved

  Scenario: R14 Validate budget amount
    Given a budget is being created
    When the amount is outside the accepted range
    Then the system rejects the budget

  Scenario: R15 Prevent duplicate budgets
    Given a budget exists for a category and month
    When the user creates another budget for the same category and month
    Then the system rejects the duplicate

  Scenario: R16 Edit a budget
    Given a budget exists
    When the user submits valid updated details
    Then the budget is updated

  Scenario: R17 Delete a budget
    Given a budget exists
    When the user deletes it
    Then the budget is removed

  Scenario: R18 Calculate monthly income
    Given income transactions exist in a month
    When the monthly summary is calculated
    Then the income total is returned

  Scenario: R19 Calculate monthly expenses
    Given expense transactions exist in a month
    When the monthly summary is calculated
    Then the expense total is returned

  Scenario: R20 Generate monthly summary
    Given income and expenses exist in a month
    When the dashboard summary is generated
    Then income, expenses, and balance are displayed
