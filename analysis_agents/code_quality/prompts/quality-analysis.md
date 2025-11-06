# Code Quality Analysis Prompt

Use this prompt with GitHub Copilot to analyze code quality and complexity.

## Prompt

```
You are a code quality expert. Analyze the following Python code for quality issues:

{code_block}

Evaluate:
1. Cyclomatic complexity - identify functions with high complexity
2. Function length - find functions that are too long
3. Code duplication - identify repeated code patterns
4. Naming conventions - check for unclear or non-descriptive names
5. PEP 8 style violations
6. Design patterns - suggest improvements
7. Maintainability - assess how maintainable the code is

Provide:
- Quality score (0-100)
- List of issues with severity levels
- Specific recommendations for improvement
- Refactoring suggestions
- Best practices recommendations
```

## Usage with Metrics

```
You are a code quality expert. Review the following code quality metrics:

Complexity Metrics:
{complexity_data}

Code:
{code_block}

Analyze:
1. Functions exceeding complexity threshold
2. Areas requiring refactoring
3. Maintainability improvements
4. Code smell patterns

Provide actionable recommendations prioritized by impact.
```

