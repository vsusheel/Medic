# Code Quality Analysis Agent

Analyzes code quality, complexity, and adherence to best practices in Python repositories.

## Features

- **Code Complexity Analysis**: Measures cyclomatic complexity and identifies complex functions
- **Style and Convention Checks**: Validates against PEP 8 and other style guides
- **Best Practices Validation**: Checks for common anti-patterns and improvements
- **Code Metrics**: Calculates maintainability index, technical debt, and quality scores
- **Refactoring Suggestions**: Provides actionable recommendations
- **Integration**: Works with context agent output for comprehensive analysis

## Installation

```bash
pip install .
```

## Usage

```bash
quality-agent /path/to/repository [options]
```

### Options

- `--output, -o`: Output file path (default: `quality_report.md`)
- `--context`: Path to context snapshot from context agent
- `--threshold`: Complexity threshold (default: 10)
- `--format`: Output format (markdown, json)

## Integration with GitHub Copilot

Use with GitHub Copilot to:
- Generate code review prompts
- Suggest refactoring opportunities
- Create quality improvement recommendations

## Output Format

Generates a markdown report including:
- Quality score overview
- Complexity hotspots
- Style violations
- Best practice recommendations
- File-by-file analysis

## Example

```bash
# Run quality analysis
quality-agent /path/to/repo --context context_snapshot.md

# Custom complexity threshold
quality-agent /path/to/repo --threshold 15
```

## References

- [PEP 8 Style Guide](https://pep8.org/)
- [awesome-copilot](https://github.com/github/awesome-copilot)

