# Security Analysis Agent

Analyzes Python repositories for security vulnerabilities and generates security reports.

## Features

- **Dependency Vulnerability Scanning**: Identifies known vulnerabilities in dependencies
- **Security Pattern Detection**: Detects common security anti-patterns
- **Secret Detection**: Scans for hardcoded secrets, API keys, and credentials
- **Insecure Configuration**: Identifies insecure default configurations
- **OWASP Top 10 Checks**: Validates against common web application vulnerabilities
- **SBOM Integration**: Uses context agent output for dependency analysis

## Installation

```bash
pip install .
```

## Usage

```bash
security-agent /path/to/repository [options]
```

### Options

- `--output, -o`: Output file path (default: `security_report.md`)
- `--context`: Path to context snapshot from context agent
- `--severity`: Minimum severity level (low, medium, high, critical)
- `--format`: Output format (markdown, json)

## Integration with GitHub Copilot

This agent can be used with GitHub Copilot to:
- Generate security-focused prompts
- Analyze code for security issues
- Create security recommendations

## Output Format

The agent generates a markdown report with:
- Executive summary
- Vulnerability list with severity
- Recommendations
- Affected files and line numbers
- References and remediation guides

## Example

```bash
# Run with context from context agent
security-agent /path/to/repo --context context_snapshot.md

# Generate JSON output
security-agent /path/to/repo --format json -o security.json
```

## References

- [OWASP Top 10](https://owasp.org/www-project-top-ten/)
- [awesome-copilot](https://github.com/github/awesome-copilot)

