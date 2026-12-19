# Report writing guide (student to complete)

Use the instructor's required format. This file is a guide, not a completed results report.

## Suggested report sections
1. Cover page and team/student details
2. Project overview and objectives
3. Scope and assumptions
4. Functional requirements R01–R20 (copy and refine from `requirements/requirements.md`)
5. BDD scenarios
6. Black-box testing:
   - Equivalence partitioning table for each requirement
   - 2-value boundary analysis table for each requirement
7. White-box testing:
   - Functions under test
   - Statement coverage test cases
   - Branch coverage test cases
   - Actual coverage report and percentage
8. Execution results (actual pass/fail outcomes)
9. Defects found and fixes
10. Conclusion

## Important
- Do not invent actual outputs, pass/fail statuses, or coverage percentages.
- For each test case, record its ID, input/condition, actual output, expected output, and result as required by the instructor's template.
- Explain boundary choices. A boundary is meaningful only after the valid range has been explicitly specified.
- For branch coverage, identify each decision and test both outcomes where feasible.
- Include screenshots of the running application and the generated coverage report if your instructor expects evidence.
