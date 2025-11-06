# Code Quality Agent Prompts

This folder contains prompts for use with GitHub Copilot to analyze code quality.

## Available Prompts

### `quality-analysis.md`
Comprehensive code quality analysis covering:
- Cyclomatic complexity
- Function length
- Code duplication
- Style violations
- Maintainability assessment

**Usage:** Use with code blocks for quality analysis and scoring.

### `refactoring-suggestions.md`
Focused prompt for generating refactoring recommendations:
- Before/after code examples
- Step-by-step refactoring plans
- Risk assessment
- Benefits analysis

**Usage:** Use when quality issues are identified to get specific refactoring guidance.

## Integration

These prompts can be used with:
- `gh copilot chat` command
- GitHub Copilot in VS Code
- Code review workflows

## Example Usage

### Single File Analysis

```bash
# Analyze a specific file
gh copilot chat \
  --prompt "$(cat prompts/quality-analysis.md | sed 's/{code_block}/Analyze this file:/')" \
  --file src/main.py
```

### Entire Repository Analysis

**Important**: The `{code_block}` placeholder is NOT automatically replaced. See [USAGE.md](USAGE.md) for detailed instructions.

**Recommended Approach - Use Context Agent:**

```bash
# Step 1: Generate context/SBOM with all code
context-agent /path/to/repo -o context_snapshot.md

# Step 2: Use context with Copilot
gh copilot chat \
  --prompt "$(cat prompts/quality-analysis-with-context.md | sed 's/{context_snapshot}/See context file:/')" \
  --file context_snapshot.md
```

**Or use the helper script:**

```bash
./prompts/run-with-repo.sh /path/to/repo
```

### Multiple Files

```bash
gh copilot chat \
  --prompt "$(cat prompts/quality-analysis.md)" \
  --file src/module1.py \
  --file src/module2.py \
  --file src/module3.py
```

### Refactoring Suggestions

```bash
gh copilot chat \
  --prompt "$(cat prompts/refactoring-suggestions.md)" \
  --file complex_function.py
```

For complete repository analysis workflows, see [USAGE.md](USAGE.md).

