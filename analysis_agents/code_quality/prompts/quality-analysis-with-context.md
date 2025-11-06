# Code Quality Analysis Prompt (with Context Agent Integration)

This version is designed to work with the context agent's SBOM output.

## Prompt

```
You are a code quality expert. Analyze the Python repository for quality issues.

Context/SBOM Information:
{context_snapshot}

The context file above contains:
- Project metadata
- SBOM components (dependencies)
- File manifest
- Code chunks for all Python files

Focus your analysis on:
1. Cyclomatic complexity - identify functions with high complexity
2. Function length - find functions that are too long
3. Code duplication - identify repeated code patterns across files
4. Naming conventions - check for unclear or non-descriptive names
5. PEP 8 style violations
6. Design patterns - suggest improvements
7. Maintainability - assess how maintainable the codebase is
8. Dependency usage - analyze how dependencies are used

Provide:
- Overall quality score (0-100) for the repository
- List of issues with severity levels (critical, high, medium, low)
- Specific file-by-file recommendations
- Refactoring suggestions with file references
- Best practices recommendations
- Prioritized action items
```

## Usage

```bash
# Step 1: Generate context with code
context-agent /path/to/repo -o context_snapshot.md

# Step 2: Use with Copilot
gh copilot chat \
  --prompt "$(cat prompts/quality-analysis-with-context.md | sed 's/{context_snapshot}/See context file below/')" \
  --file context_snapshot.md
```

## Alternative: With Metrics

```
You are a code quality expert. Review the code quality analysis for this repository.

Quality Metrics Report:
{quality_metrics}

Context/SBOM:
{context_snapshot}

Analyze:
1. Correlation between metrics and actual code patterns
2. Functions exceeding complexity threshold (from metrics)
3. Areas requiring refactoring (prioritized)
4. Maintainability improvements based on metrics
5. Code smell patterns across the repository

Provide actionable recommendations prioritized by impact and effort.
```

