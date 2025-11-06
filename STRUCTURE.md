# GitHub Medic - Project Structure

This document outlines the complete structure of the GitHub Medic repository.

## Directory Structure

```
Medic/
├── .gitignore                    # Git ignore rules for all agents
├── README.md                     # Main project README
├── CONTRIBUTING.md               # Contribution guidelines
├── STRUCTURE.md                  # This file
│
├── context_agent/                # Context and SBOM Generation Agent
│   ├── .gitignore               # Agent-specific gitignore
│   ├── README.md                # Context agent documentation
│   ├── pyproject.toml           # Python project configuration
│   └── context_agent/           # Python package
│       ├── __init__.py
│       ├── cli.py               # Command-line interface
│       ├── context_builder.py  # Context building logic
│       ├── copilot.py           # GitHub Copilot integration
│       ├── markdown.py          # Markdown output generation
│       └── version.py           # Version information
│
├── analysis_agents/              # Analysis Agents Collection
│   ├── security/                # Security Analysis Agent
│   │   └── README.md
│   ├── code_quality/            # Code Quality Analysis Agent
│   │   └── README.md
│   ├── test_coverage/           # Test Coverage Analysis Agent
│   │   └── README.md
│   └── documentation/           # Documentation Analysis Agent
│       └── README.md
│
├── sonarqube_agent/             # SonarQube Findings Parser and Integrator
│   ├── README.md                # SonarQube agent documentation
│   ├── pyproject.toml           # Python project configuration
│   └── sonarqube_agent/         # Python package
│       ├── __init__.py
│       ├── cli.py               # Command-line interface
│       ├── parser.py            # CSV parser
│       ├── markdown.py          # Markdown report generation
│       ├── sharing.py           # Utilities for sharing with other agents
│       └── version.py           # Version information
│
└── summary_agent/               # Summary and Aggregation Agent
    └── README.md
```

## Agent Overview

### 1. Context Agent ✅ (Implemented)

**Location:** `context_agent/`

**Purpose:** Generates Software Bill of Materials (SBOM) and context snapshots

**Status:** Fully implemented with:
- SBOM generation with PURLs
- Dependency analysis
- Project metadata extraction
- Integrity verification
- GitHub Copilot integration

**Usage:**
```bash
cd context_agent
pip install .
context-agent /path/to/repo -o context_snapshot.md
```

### 2. Analysis Agents 📋 (Planned)

**Location:** `analysis_agents/`

#### Security Agent
- Vulnerability scanning
- Secret detection
- Security pattern analysis

#### Code Quality Agent
- Complexity analysis
- Style checking
- Best practices validation

#### Test Coverage Agent
- Coverage measurement
- Missing test detection
- Test quality assessment

#### Documentation Agent
- Documentation completeness
- API documentation analysis
- README quality assessment

### 3. SonarQube Agent ✅ (Implemented)

**Location:** `sonarqube_agent/`

**Purpose:** Parses SonarQube CSV findings and integrates with other agents

**Status:** Fully implemented with:
- CSV parsing with flexible column mapping
- Path normalization relative to repository
- Context agent integration
- JSON export for other agents
- Markdown report generation
- Sharing utilities for cross-agent reference

**Usage:**
```bash
cd sonarqube_agent
pip install .
sonarqube-agent sonarqube_export.csv --repo /path/to/repo --context context_snapshot.md
```

### 4. Summary Agent ✅ (Implemented)

**Location:** `summary_agent/`

**Purpose:** Aggregates all agent outputs into comprehensive reports

**Features:**
- Multi-agent aggregation
- Executive summaries
- Prioritized recommendations

## File Types

- **README.md**: Documentation for each agent
- **pyproject.toml**: Python project configuration (for installable agents)
- **.gitignore**: Git ignore rules
- **__init__.py**: Python package initialization

## Integration Points

All agents follow patterns from [awesome-copilot](https://github.com/github/awesome-copilot):

1. **CLI Interface**: Consistent command-line interfaces
2. **Markdown Output**: Standard markdown report format
3. **Copilot Integration**: Support for `gh copilot chat` integration
4. **Context Sharing**: Analysis agents can use context agent output

## Workflow

```
1. Context Agent → Generate SBOM and context snapshot
2. Analysis Agents → Generate specialized reports
   ├── Security Agent
   ├── Code Quality Agent
   ├── Test Coverage Agent
   └── Documentation Agent
3. Summary Agent → Aggregate all findings
```

## Next Steps

1. ✅ Implement Security Agent
2. ✅ Implement Code Quality Agent
3. ✅ Implement Test Coverage Agent
4. ✅ Implement Documentation Agent
5. ✅ Implement SonarQube Agent
6. ✅ Implement Summary Agent
7. Create unified CLI for running all agents
8. Enhance cross-agent integration (e.g., security agent using SonarQube vulnerability findings)

