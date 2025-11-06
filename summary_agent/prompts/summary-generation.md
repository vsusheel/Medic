# Summary Generation Prompt

Use this prompt with GitHub Copilot to generate executive summaries from analysis reports.

## Prompt

```
You are a technical analyst. Generate an executive summary from the following analysis reports:

Security Analysis:
{security_report}

Code Quality Analysis:
{quality_report}

Test Coverage Analysis:
{coverage_report}

Documentation Analysis:
{docs_report}

Generate:
1. Executive summary (2-3 paragraphs)
2. Key findings (bulleted list)
3. Overall health score (0-100)
4. Top 5 prioritized recommendations
5. Risk assessment (low/medium/high/critical)

Focus on:
- Actionable insights
- Prioritized recommendations
- Clear communication for technical and non-technical stakeholders
- Risk-based prioritization
```

## Usage with Individual Reports

```
You are a technical analyst. Synthesize the following analysis report into a concise summary:

Report:
{report_content}

Provide:
1. One-paragraph summary
2. Key metrics (3-5 bullet points)
3. Critical issues (if any)
4. Top 3 recommendations
5. Overall status (✅ good, ⚠️ needs attention, ❌ critical)

Format for executive presentation.
```

