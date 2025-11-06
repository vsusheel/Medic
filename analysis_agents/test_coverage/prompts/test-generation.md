# Test Generation Prompt

Prompt for generating test cases for uncovered code.

## Prompt

```
You are a test engineer. Generate comprehensive test cases for the following code:

Code to test:
{code_block}

Existing tests:
{existing_tests}

Generate:
1. Unit tests for all functions
2. Edge case tests
3. Error handling tests
4. Integration tests if needed
5. Test data fixtures

Follow:
- pytest conventions
- AAA pattern (Arrange, Act, Assert)
- Clear test names
- Comprehensive assertions
- Mocking where appropriate

Provide complete, runnable test code.
```

