# Test Coverage Agent Prompts

This folder contains prompts for use with GitHub Copilot to analyze and improve test coverage.

## Available Prompts

### `coverage-analysis.md`
Comprehensive test coverage analysis covering:
- Coverage percentage estimation
- Missing test identification
- Edge case coverage
- Test quality assessment

**Usage:** Use with source code and test files to analyze coverage gaps.

### `test-generation.md`
Prompt for generating test cases:
- Unit tests for uncovered functions
- Edge case tests
- Error handling tests
- Integration tests

**Usage:** Use to generate test code for functions without coverage.

## Integration

These prompts can be used with:
- `gh copilot chat` command
- GitHub Copilot in VS Code
- Test-driven development workflows

## Example Usage

```bash
# Analyze test coverage
gh copilot chat --prompt "$(cat prompts/coverage-analysis.md)" --file src/main.py tests/test_main.py

# Generate missing tests
gh copilot chat --prompt "$(cat prompts/test-generation.md)" --file src/uncovered_function.py
```

