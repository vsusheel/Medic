# Code Quality Agent Prompts

This folder contains prompts for use with GitHub Copilot to analyze code quality.

## Available Prompts

### `quality-analysis.md`
Comprehensive code quality analysis covering:
- Cyclomatic complexity
- Function length
- Code duplication
- Style violations
- Maintainability assessment

**Usage:** Use with code blocks for quality analysis and scoring.

### `refactoring-suggestions.md`
Focused prompt for generating refactoring recommendations:
- Before/after code examples
- Step-by-step refactoring plans
- Risk assessment
- Benefits analysis

**Usage:** Use when quality issues are identified to get specific refactoring guidance.

## Integration

These prompts can be used with:
- `gh copilot chat` command
- GitHub Copilot in VS Code
- Code review workflows

## Example Usage

```bash
# Analyze code quality
gh copilot chat --prompt "$(cat prompts/quality-analysis.md)"

# Get refactoring suggestions
gh copilot chat --prompt "$(cat prompts/refactoring-suggestions.md)" --file complex_function.py
```

