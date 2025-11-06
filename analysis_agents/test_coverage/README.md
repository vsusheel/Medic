# Test Coverage Analysis Agent

Analyzes test coverage and identifies gaps in test suites for Python repositories.

## Features

- **Coverage Analysis**: Measures code coverage percentage
- **Missing Test Detection**: Identifies untested functions, classes, and modules
- **Coverage Reporting**: Generates detailed coverage reports
- **Test Quality Assessment**: Evaluates test effectiveness and quality
- **Integration**: Works with pytest, unittest, and other testing frameworks
- **SBOM Integration**: Uses context agent output for comprehensive analysis

## Installation

```bash
pip install .
```

## Usage

```bash
coverage-agent /path/to/repository [options]
```

### Options

- `--output, -o`: Output file path (default: `coverage_report.md`)
- `--context`: Path to context snapshot from context agent
- `--threshold`: Minimum coverage threshold (default: 80%)
- `--format`: Output format (markdown, json, html)

## Integration with GitHub Copilot

Use with GitHub Copilot to:
- Generate test case suggestions
- Identify missing test scenarios
- Create test improvement recommendations

## Output Format

Generates a markdown report with:
- Coverage summary and statistics
- Untested code sections
- Test recommendations
- Coverage trends (if historical data available)
- File-by-file coverage details

## Example

```bash
# Run coverage analysis
coverage-agent /path/to/repo --context context_snapshot.md

# Set custom threshold
coverage-agent /path/to/repo --threshold 90
```

## References

- [Coverage.py Documentation](https://coverage.readthedocs.io/)
- [awesome-copilot](https://github.com/github/awesome-copilot)

