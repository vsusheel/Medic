# Recommendations Generation Prompt

Prompt for generating prioritized recommendations from aggregated analysis.

## Prompt

```
You are a technical advisor. Based on the following analysis results, generate prioritized recommendations:

Analysis Results:
- Security Issues: {security_issues_count} (Critical: {critical}, High: {high})
- Quality Issues: {quality_issues_count}
- Test Coverage: {coverage_percentage}%
- Documentation Coverage: {docs_percentage}%

Specific Issues:
{issues_list}

Generate:
1. Immediate actions (critical/high priority)
2. Short-term improvements (within 1-2 sprints)
3. Long-term improvements (strategic)
4. Quick wins (low effort, high impact)
5. Risk mitigation strategies

Format as:
- Priority level (P0 = urgent, P1 = high, P2 = medium, P3 = low)
- Action item
- Effort estimate
- Expected impact
- Dependencies

Provide actionable, prioritized recommendations.
```

