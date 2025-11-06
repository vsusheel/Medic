# SonarQube Agent

Parses SonarQube CSV findings and integrates them with other Medic agents (analysis agents and context agent).

## Features

- **CSV Parsing**: Parses SonarQube CSV export files
- **Path Normalization**: Normalizes file paths relative to repository root
- **Context Integration**: Enhances findings with context agent SBOM data
- **Metrics Calculation**: Aggregates findings by severity, type, and file
- **Report Generation**: Creates markdown reports with findings organized by severity
- **JSON Export**: Exports findings as JSON for use by other agents
- **Cross-Agent Integration**: Findings can be referenced by security, quality, coverage, and documentation agents

## Installation

```bash
pip install .
```

## Usage

### Basic Usage

```bash
sonarqube-agent sonarqube_export.csv -o sonarqube_report.md
```

### With Repository Path

```bash
sonarqube-agent sonarqube_export.csv --repo /path/to/repo -o sonarqube_report.md
```

### With Context Agent Integration

```bash
# First generate context
context-agent /path/to/repo -o context_snapshot.md

# Then use SonarQube agent with context
sonarqube-agent sonarqube_export.csv \
  --repo /path/to/repo \
  --context context_snapshot.md \
  -o sonarqube_report.md
```

### Export JSON for Other Agents

```bash
sonarqube-agent sonarqube_export.csv \
  --export-json sonarqube_findings.json \
  --format json
```

### Filter by Severity

```bash
# Only show critical and blocker issues
sonarqube-agent sonarqube_export.csv --severity critical -o report.md
```

## Integration with Other Agents

### With Security Agent

Security agent can reference SonarQube vulnerability findings:

```bash
# Run SonarQube agent
sonarqube-agent sonarqube_export.csv --export-json sonarqube_findings.json --format json

# Security agent can use the JSON file
security-agent /path/to/repo --context context_snapshot.md
# (Future: --sonarqube-findings sonarqube_findings.json)
```

### With Quality Agent

Quality agent can cross-reference SonarQube code smell findings:

```bash
# Both agents analyze same repository
sonarqube-agent sonarqube_export.csv -o sonarqube_report.md
quality-agent /path/to/repo --context context_snapshot.md -o quality_report.md

# Compare findings in summary agent
```

### With Summary Agent

Summary agent can aggregate SonarQube findings:

```bash
summary-agent /path/to/repo \
  --context context_snapshot.md \
  --security-report security_report.md \
  --quality-report quality_report.md \
  --sonarqube-report sonarqube_report.md \
  -o summary_report.md
```

## SonarQube CSV Format

The agent supports common SonarQube CSV export formats. Supported columns:

- `Rule` / `Rule Key` - Rule identifier
- `Severity` - BLOCKER, CRITICAL, MAJOR, MINOR, INFO
- `Message` / `Description` - Issue message
- `File` / `File Path` / `Component` - File path
- `Line` / `Line Number` - Line number
- `Effort` / `Debt` - Estimated effort
- `Type` / `Issue Type` - BUG, VULNERABILITY, CODE_SMELL
- `Status` - Issue status
- `Author` - Issue author
- `Creation Date` - When issue was created
- `Update Date` - When issue was last updated

## Output Format

The agent generates markdown reports with:

1. **Executive Summary** - Overall metrics and status
2. **Metrics Overview** - Detailed breakdown tables
3. **Findings by Severity** - Organized by BLOCKER → INFO
4. **Findings by Type** - BUG, VULNERABILITY, CODE_SMELL
5. **Findings by File** - Issues grouped by file
6. **Recommendations** - Prioritized action items

## JSON Export Format

When using `--export-json`, the agent exports findings in a structured JSON format:

```json
{
  "findings": [
    {
      "rule_key": "python:S1234",
      "rule_name": "Rule name",
      "severity": "MAJOR",
      "message": "Issue description",
      "file_path": "src/main.py",
      "line_number": 42,
      "type": "CODE_SMELL",
      ...
    }
  ],
  "metrics": {
    "total_findings": 150,
    "blocker_count": 2,
    "critical_count": 5,
    ...
  },
  "source": "sonarqube_export.csv",
  "generated_at": "2024-01-01T00:00:00Z"
}
```

## Workflow Integration

Complete workflow example:

```bash
# 1. Generate context/SBOM
context-agent /path/to/repo -o context_snapshot.md

# 2. Export SonarQube findings (from SonarQube server)
# (manually export CSV from SonarQube)

# 3. Parse SonarQube findings
sonarqube-agent sonarqube_export.csv \
  --repo /path/to/repo \
  --context context_snapshot.md \
  --export-json sonarqube_findings.json \
  -o sonarqube_report.md

# 4. Run other analysis agents
security-agent /path/to/repo --context context_snapshot.md -o security_report.md
quality-agent /path/to/repo --context context_snapshot.md -o quality_report.md

# 5. Generate summary with all findings
summary-agent /path/to/repo \
  --context context_snapshot.md \
  --security-report security_report.md \
  --quality-report quality_report.md \
  --sonarqube-report sonarqube_report.md \
  -o summary_report.md
```

## Benefits

- **Unified Reporting**: SonarQube findings integrated with other analysis results
- **Cross-Reference**: Other agents can reference SonarQube findings
- **Comprehensive View**: Single source of truth for all code quality issues
- **CI/CD Integration**: Can be automated in pipelines

## References

- [SonarQube Documentation](https://docs.sonarqube.org/)
- [SonarQube CSV Export](https://docs.sonarqube.org/latest/user-guide/issues/)

