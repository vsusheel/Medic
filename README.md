# GitHub Medic

A collection of specialized AI agents for comprehensive repository analysis and documentation. Inspired by [awesome-copilot](https://github.com/github/awesome-copilot).

## Agents

### 1. Context Agent

Generates Software Bill of Materials (SBOM) and context snapshots for Python repositories.

**Features:**
- Traverses Python repositories and captures modules
- Splits code into hashed chunks with integrity verification
- Generates SBOM with dependency information, PURLs, and metadata
- Extracts project metadata (authors, license, URLs)
- Produces integrity-protected markdown documents

**Usage:**
```bash
cd context_agent
pip install .
context-agent /path/to/repo -o context_snapshot.md
```

### 2. Analysis Agents

**All analysis agents take the context agent's SBOM output as input** for comprehensive analysis.

Specialized agents for code analysis:

#### Security Agent
- Identifies security vulnerabilities
- **Analyzes dependencies from SBOM** for vulnerabilities
- Checks for common security issues
- Detects hardcoded secrets
- Generates security reports

#### Code Quality Agent
- Code complexity analysis
- Style and convention checks
- Best practices validation
- Quality metrics reporting
- **Uses file list from context SBOM**

#### Test Coverage Agent
- Test coverage analysis
- Missing test detection
- Coverage reporting
- Test quality assessment
- **Uses file structure from context SBOM**

#### Documentation Agent
- Documentation completeness checks
- API documentation analysis
- README quality assessment
- Documentation gap identification
- **Uses project metadata from context SBOM**

### 3. SonarQube Agent

Parses SonarQube CSV findings and integrates them with other agents.

**Features:**
- Parses SonarQube CSV export files
- Normalizes file paths relative to repository
- Enhances findings with context agent SBOM data
- Exports JSON for use by other analysis agents
- **Shares findings with analysis agents and context agent for reference**

**Usage:**
```bash
cd sonarqube_agent
pip install .
sonarqube-agent sonarqube_export.csv --repo /path/to/repo --context context_snapshot.md
```

### 4. Summary Agent

Aggregates and synthesizes findings from all agents into comprehensive reports.

**Features:**
- Combines outputs from all agents
- Generates executive summaries
- Creates actionable recommendations
- Produces formatted reports

## Structure

```
Medic/
├── context_agent/          # Context and SBOM generation
├── analysis_agents/
│   ├── security/           # Security analysis agent
│   ├── code_quality/       # Code quality analysis agent
│   ├── test_coverage/      # Test coverage analysis agent
│   └── documentation/      # Documentation analysis agent
├── sonarqube_agent/        # SonarQube findings parser and integrator
├── summary_agent/          # Summary and aggregation agent
└── README.md               # This file
```

## Installation

Each agent can be installed independently:

```bash
# Context Agent
cd context_agent && pip install .

# Analysis Agents (example)
cd analysis_agents/security && pip install .

# SonarQube Agent
cd sonarqube_agent && pip install .

# Summary Agent
cd summary_agent && pip install .
```

## Usage

### Complete Workflow

```bash
# Step 1: Generate Context/SBOM
cd context_agent
pip install .
context-agent /path/to/repo -o context_snapshot.md

# Step 2: Run Analysis Agents (use context output)
cd ../analysis_agents/security
pip install .
security-agent /path/to/repo --context context_snapshot.md -o security_report.md

cd ../code_quality
pip install .
quality-agent /path/to/repo --context context_snapshot.md -o quality_report.md

cd ../test_coverage
pip install .
coverage-agent /path/to/repo --context context_snapshot.md -o coverage_report.md

cd ../documentation
pip install .
docs-agent /path/to/repo --context context_snapshot.md -o docs_report.md

# Step 2.5: Parse SonarQube findings (if available)
cd ../sonarqube_agent
pip install .
sonarqube-agent sonarqube_export.csv \
  --repo /path/to/repo \
  --context context_snapshot.md \
  --export-json sonarqube_findings.json \
  -o sonarqube_report.md

# Step 3: Generate Summary
cd ../../summary_agent
pip install .
summary-agent /path/to/repo \
  --context context_snapshot.md \
  --security-report security_report.md \
  --quality-report quality_report.md \
  --coverage-report coverage_report.md \
  --docs-report docs_report.md \
  --sonarqube-report sonarqube_report.md \
  -o summary_report.md
```

### Run Individual Agents

All analysis agents accept the `--context` or `--sbom` parameter to use context agent output:

```bash
# Security Agent with context
security-agent /path/to/repo --context context_snapshot.md

# Or use --sbom flag
security-agent /path/to/repo --sbom context_snapshot.md
```

### Run All Agents

```bash
# Run complete analysis pipeline
medic-analyze /path/to/repo
```

## Integration with GitHub Copilot

All agents are designed to work with GitHub Copilot and follow patterns from [awesome-copilot](https://github.com/github/awesome-copilot):

- Structured prompts and instructions
- Markdown output formats
- CLI interfaces compatible with Copilot workflows
- Integration with `gh copilot chat` where appropriate

## Contributing

Contributions are welcome! Please see individual agent directories for specific contribution guidelines.

## License

MIT License - see individual agent directories for license information.

## References

- [awesome-copilot](https://github.com/github/awesome-copilot) - Community-contributed Copilot instructions and configurations
- [GitHub Copilot Documentation](https://docs.github.com/en/copilot)

