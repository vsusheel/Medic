# Documentation Analysis Agent

Analyzes documentation completeness, quality, and identifies gaps in Python repositories.

## Features

- **Documentation Completeness**: Checks for missing docstrings and documentation
- **API Documentation Analysis**: Validates API documentation coverage
- **README Quality Assessment**: Evaluates README completeness and quality
- **Documentation Gap Identification**: Finds undocumented functions, classes, and modules
- **Style Validation**: Checks documentation style and format
- **Integration**: Uses context agent output for comprehensive analysis

## Installation

```bash
pip install .
```

## Usage

```bash
docs-agent /path/to/repository [options]
```

### Options

- `--output, -o`: Output file path (default: `docs_report.md`)
- `--context`: Path to context snapshot from context agent
- `--check-readme`: Include README analysis (default: true)
- `--format`: Output format (markdown, json)

## Integration with GitHub Copilot

Use with GitHub Copilot to:
- Generate documentation suggestions
- Create missing docstrings
- Improve documentation quality

## Output Format

Generates a markdown report with:
- Documentation coverage summary
- Missing documentation list
- Quality scores
- Recommendations for improvement
- File-by-file documentation status

## Example

```bash
# Run documentation analysis
docs-agent /path/to/repo --context context_snapshot.md

# Skip README analysis
docs-agent /path/to/repo --no-check-readme
```

## References

- [PEP 257 - Docstring Conventions](https://peps.python.org/pep-0257/)
- [awesome-copilot](https://github.com/github/awesome-copilot)

