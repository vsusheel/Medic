# Documentation Agent Prompts

This folder contains prompts for use with GitHub Copilot to analyze and generate documentation.

## Available Prompts

### `docs-analysis.md`
Comprehensive documentation analysis covering:
- Missing docstrings
- Incomplete documentation
- Documentation quality assessment
- README completeness

**Usage:** Use with code to identify documentation gaps and quality issues.

### `docstring-generation.md`
Prompt for generating docstrings:
- Module-level docstrings
- Class docstrings
- Function docstrings with full signatures
- Multiple style support (Google, NumPy, Sphinx)

**Usage:** Use to generate missing or improve existing docstrings.

## Integration

These prompts can be used with:
- `gh copilot chat` command
- GitHub Copilot in VS Code
- Documentation generation workflows

## Example Usage

```bash
# Analyze documentation
gh copilot chat --prompt "$(cat prompts/docs-analysis.md)" --file src/module.py

# Generate docstrings
gh copilot chat --prompt "$(cat prompts/docstring-generation.md)" --file src/undocumented_function.py"
```

## Docstring Styles

The prompts support multiple docstring formats:
- **Google Style**: Clean, readable format
- **NumPy Style**: Scientific computing format
- **Sphinx Style**: ReStructuredText format

