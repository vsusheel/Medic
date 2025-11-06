# SonarQube CSV Format Guide

This document describes the expected CSV format for SonarQube findings.

## Exporting from SonarQube

### Via SonarQube Web UI

1. Navigate to your project in SonarQube
2. Go to **Issues** page
3. Apply any filters you want
4. Click **Export** → **CSV**
5. Download the CSV file

### Via SonarQube API

```bash
# Get issues as CSV
curl -u TOKEN: \
  "https://your-sonarqube-server/api/issues/search?componentKeys=your-project&format=csv" \
  -o sonarqube_export.csv
```

## Expected CSV Format

The agent supports flexible column mapping. Common column names include:

### Required Columns

- **Rule** / **Rule Key** - Rule identifier (e.g., `python:S1234`)
- **Severity** - Issue severity (BLOCKER, CRITICAL, MAJOR, MINOR, INFO)
- **Message** / **Description** - Issue description
- **File** / **File Path** / **Component** - File path

### Optional Columns

- **Line** / **Line Number** - Line number where issue occurs
- **Effort** / **Debt** - Estimated effort to fix
- **Type** / **Issue Type** - BUG, VULNERABILITY, CODE_SMELL
- **Status** - Issue status (OPEN, CLOSED, CONFIRMED, etc.)
- **Author** - Issue author
- **Creation Date** - When issue was created
- **Update Date** - When issue was last updated

## Example CSV Format

```csv
Rule,Severity,Message,File,Line,Effort,Type,Status
python:S1234,MAJOR,"Function has too many parameters",src/main.py,42,5min,CODE_SMELL,OPEN
python:S5678,CRITICAL,"SQL injection vulnerability",src/database.py,123,15min,VULNERABILITY,OPEN
python:S9012,MINOR,"Function is too complex",src/utils.py,56,10min,CODE_SMELL,OPEN
```

## Column Mapping

The agent automatically detects column names using these mappings:

| Standard Name | Possible CSV Column Names |
|--------------|-------------------------|
| Rule | Rule, rule, Rule Key, rule_key |
| Severity | Severity, severity, Severity Level, severity_level |
| Message | Message, message, Description, description |
| File | File, file, File Path, file_path, Component, component |
| Line | Line, line, Line Number, line_number, Start Line, start_line |
| Effort | Effort, effort, Debt, debt |
| Type | Type, type, Issue Type, issue_type |
| Status | Status, status, Resolution, resolution |
| Author | Author, author, Assignee, assignee |
| Creation Date | Creation Date, creation_date, Created, created |
| Update Date | Update Date, update_date, Updated, updated |

## Delimiter Detection

The agent automatically detects CSV delimiter (comma, semicolon, tab) using Python's CSV sniffer.

## File Path Handling

### Absolute Paths

If file paths are absolute, provide `--repo` parameter to normalize them:

```bash
sonarqube-agent export.csv --repo /path/to/repo
```

### Relative Paths

If paths are already relative, they'll be used as-is.

### Path Matching with Context

When using `--context`, the agent will try to match SonarQube file paths with files from the context agent's manifest.

## Troubleshooting

### CSV Not Parsing

1. Check that the file is valid CSV
2. Verify required columns exist (Rule, Severity, Message, File)
3. Check encoding (should be UTF-8)

### Path Mismatches

1. Use `--repo` to normalize paths
2. Use `--context` to match with context agent files
3. Check that file paths in CSV match actual repository structure

### Missing Columns

The agent will work with just the required columns. Optional columns enhance the report but aren't necessary.

## Example: Complete Workflow

```bash
# 1. Export from SonarQube (via web UI or API)
# Save as: sonarqube_export.csv

# 2. Generate context
context-agent /path/to/repo -o context_snapshot.md

# 3. Parse SonarQube findings
sonarqube-agent sonarqube_export.csv \
  --repo /path/to/repo \
  --context context_snapshot.md \
  --export-json sonarqube_findings.json \
  -o sonarqube_report.md

# 4. Use JSON export with other agents (future enhancement)
# security-agent ... --sonarqube-findings sonarqube_findings.json
```

