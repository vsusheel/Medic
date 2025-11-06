# Documentation Analysis Prompt

Use this prompt with GitHub Copilot to analyze documentation completeness.

## Prompt

```
You are a technical writing expert. Analyze the documentation for the following code:

Code:
{code_block}

Documentation:
{existing_docs}

Analyze:
1. Missing docstrings
2. Incomplete docstrings
3. Documentation quality
4. Missing examples
5. API documentation gaps
6. README completeness

Provide:
- List of undocumented functions/classes
- Suggestions for improving existing documentation
- Examples of well-documented code
- Documentation best practices recommendations
```

## Usage with Module Structure

```
You are a technical writing expert. Review documentation for this module:

Module Structure:
{module_structure}

Documentation Status:
{docs_status}

Code:
{code_block}

Analyze:
1. Documentation coverage percentage
2. Missing docstrings for public APIs
3. Quality of existing docstrings
4. PEP 257 compliance
5. Missing type hints documentation

Provide:
- Documentation improvement plan
- Specific docstring suggestions
- Examples following Google/NumPy style
```

