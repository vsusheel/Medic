# Summary Agent Prompts

This folder contains prompts for use with GitHub Copilot to generate executive summaries and recommendations.

## Available Prompts

### `summary-generation.md`
Comprehensive summary generation covering:
- Executive summaries from multiple reports
- Key findings aggregation
- Overall health scoring
- Risk assessment

**Usage:** Use with multiple analysis reports to generate executive summaries.

### `recommendations.md`
Focused prompt for generating prioritized recommendations:
- Immediate actions
- Short-term improvements
- Long-term strategic improvements
- Quick wins

**Usage:** Use with aggregated analysis results to get actionable recommendations.

## Integration

These prompts can be used with:
- `gh copilot chat` command
- GitHub Copilot in VS Code
- Report generation workflows

## Example Usage

```bash
# Generate executive summary
gh copilot chat --prompt "$(cat prompts/summary-generation.md)" \
  --file security_report.md quality_report.md coverage_report.md

# Generate recommendations
gh copilot chat --prompt "$(cat prompts/recommendations.md)" \
  --file summary_report.md
```

## Output Format

The prompts are designed to generate:
- Executive summaries suitable for stakeholders
- Prioritized action items
- Risk-based recommendations
- Clear, actionable insights

