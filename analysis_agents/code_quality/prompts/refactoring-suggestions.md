# Refactoring Suggestions Prompt

Prompt for generating specific refactoring recommendations.

## Prompt

```
You are a senior software engineer providing code review and refactoring suggestions.

Code to review:
{code_block}

Issues identified:
{quality_issues}

Provide:
1. Specific refactoring suggestions for each issue
2. Code examples showing before/after refactoring
3. Benefits of each refactoring
4. Potential risks or considerations
5. Step-by-step refactoring plan

Focus on:
- Reducing complexity
- Improving readability
- Enhancing maintainability
- Following Python best practices
- Preserving functionality
```

