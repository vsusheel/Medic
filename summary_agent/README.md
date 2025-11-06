# Summary Agent

Aggregates and synthesizes findings from all analysis agents into comprehensive reports.

## Features

- **Multi-Agent Aggregation**: Combines outputs from all analysis agents
- **Executive Summaries**: Creates high-level overview reports
- **Actionable Recommendations**: Prioritizes and categorizes recommendations
- **Report Formatting**: Produces formatted markdown, HTML, or JSON reports
- **Trend Analysis**: Tracks changes over time (if historical data available)
- **GitHub Copilot Integration**: Generates prompts for Copilot-based analysis

## Installation

```bash
pip install .
```

## Usage

```bash
summary-agent /path/to/repository [options]
```

### With SonarQube Findings

```bash
summary-agent /path/to/repo \
  --context context_snapshot.md \
  --security-report security_report.md \
  --quality-report quality_report.md \
  --coverage-report coverage_report.md \
  --docs-report docs_report.md \
  --sonarqube-report sonarqube_report.md \
  -o summary_report.md
```

### Options

- `--output, -o`: Output file path (default: `summary_report.md`)
- `--context`: Path to context snapshot from context agent
- `--security-report`: Path to security analysis report
- `--quality-report`: Path to code quality report
- `--coverage-report`: Path to test coverage report
- `--docs-report`: Path to documentation report
- `--format`: Output format (markdown, html, json)
- `--all`: Run all agents and generate summary (requires all agents installed)

## Integration with GitHub Copilot

This agent can be used with GitHub Copilot to:
- Generate comprehensive project analysis prompts
- Create executive summaries
- Synthesize multiple analysis reports

## Output Format

Generates a comprehensive report including:
- Executive summary
- Key findings from all agents
- Prioritized recommendations
- Risk assessment
- Action items
- Detailed metrics

## Example

```bash
# Generate summary from existing reports
summary-agent /path/to/repo \
  --context context_snapshot.md \
  --security-report security_report.md \
  --quality-report quality_report.md \
  --coverage-report coverage_report.md \
  --docs-report docs_report.md

# Run all agents and generate summary
summary-agent /path/to/repo --all
```

## Workflow Integration

The summary agent is designed to work as the final step in the analysis pipeline:

1. Context Agent → Generates SBOM and context snapshot
2. Analysis Agents → Generate specialized reports
3. Summary Agent → Aggregates all findings

## References

- [awesome-copilot](https://github.com/github/awesome-copilot)
- [GitHub Copilot Documentation](https://docs.github.com/en/copilot)

