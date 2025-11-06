# Test Coverage Analysis Prompt

Use this prompt with GitHub Copilot to analyze test coverage.

## Prompt

```
You are a testing expert. Analyze the test coverage for the following code:

Source Code:
{source_code}

Test Code:
{test_code}

Analyze:
1. Coverage percentage estimation
2. Functions without test coverage
3. Edge cases not covered
4. Integration test needs
5. Test quality assessment

Provide:
- Coverage report with missing coverage areas
- Recommendations for additional tests
- Test case suggestions for uncovered code
- Priority list for test improvements
```

## Usage with Coverage Data

```
You are a testing expert. Review the following test coverage data:

Coverage Report:
{coverage_data}

Source Files:
{source_files}

Test Files:
{test_files}

Analyze:
1. Gaps in test coverage
2. Critical paths without tests
3. Missing test scenarios
4. Test quality issues

Provide:
- Prioritized list of tests to add
- Specific test case suggestions
- Testing strategy recommendations
```

