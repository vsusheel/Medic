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

### 3. Summary Agent 📋 (Planned)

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

1. Implement Security Agent
2. Implement Code Quality Agent
3. Implement Test Coverage Agent
4. Implement Documentation Agent
5. Implement Summary Agent
6. Create unified CLI for running all agents

