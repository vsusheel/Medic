# Analysis Agents

This directory contains specialized analysis agents that work with the context agent's SBOM output.

## Using Context Agent Output

All analysis agents can take the context agent's markdown output (SBOM format) as input using the `--context` or `--sbom` parameter:

```bash
# First, generate context/SBOM
cd ../context_agent
context-agent /path/to/repo -o context_snapshot.md

# Then use it with analysis agents
cd ../analysis_agents/security
security-agent /path/to/repo --context context_snapshot.md -o security_report.md
```

## What the Context Provides

The context agent's SBOM output includes:

1. **Project Metadata**: Name, version, description, authors, license
2. **SBOM Components**: Dependencies with PURLs, versions, licenses
3. **File Manifest**: List of all files with hashes and sizes
4. **File Details**: Code chunks, imports, functions, classes
5. **Dependency Inventory**: Raw dependency specifications

## How Agents Use Context

### Security Agent
- Analyzes dependencies from SBOM for vulnerabilities
- Checks for unspecified versions
- Identifies known vulnerable packages
- Uses file manifest for comprehensive scanning

### Code Quality Agent
- Uses file list from manifest to prioritize analysis
- Leverages project metadata for context
- Can focus on specific components from SBOM

### Test Coverage Agent
- Uses file manifest to identify source files
- Matches test files with source files
- Analyzes coverage based on SBOM structure

### Documentation Agent
- Uses file list to ensure comprehensive coverage
- Leverages project metadata for README quality
- Analyzes documentation based on SBOM components

## Workflow

1. **Generate Context/SBOM**:
   ```bash
   context-agent /path/to/repo -o context_snapshot.md
   ```

2. **Run Analysis Agents** (can be run in parallel):
   ```bash
   security-agent /path/to/repo --context context_snapshot.md -o security_report.md
   quality-agent /path/to/repo --context context_snapshot.md -o quality_report.md
   coverage-agent /path/to/repo --context context_snapshot.md -o coverage_report.md
   docs-agent /path/to/repo --context context_snapshot.md -o docs_report.md
   ```

3. **Generate Summary**:
   ```bash
   summary-agent /path/to/repo \
     --context context_snapshot.md \
     --security-report security_report.md \
     --quality-report quality_report.md \
     --coverage-report coverage_report.md \
     --docs-report docs_report.md \
     -o summary_report.md
   ```

## Benefits of Using Context

- **Efficiency**: Agents don't need to re-scan the repository
- **Consistency**: All agents work with the same snapshot
- **Dependency Analysis**: Access to structured SBOM data
- **File Tracking**: Use file hashes to track changes
- **Metadata**: Leverage project information for better analysis

## Context Parser

All agents use a shared `context_parser` module located in `_shared/context_parser.py` to parse the context agent's markdown output. This ensures consistent parsing across all agents.

