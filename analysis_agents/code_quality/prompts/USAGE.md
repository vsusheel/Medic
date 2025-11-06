# Using Quality Analysis Prompt with Entire Repository

## The Problem

The `{code_block}` placeholder in `quality-analysis.md` is **not automatically replaced**. You need to manually provide the code context when using `gh copilot chat`.

## Solution Options

### Option 1: Use Context Agent Output (Recommended)

The context agent already creates a comprehensive markdown file with all code. Use that:

```bash
# Step 1: Generate context/SBOM with code included
context-agent /path/to/repo -o context_snapshot.md

# Step 2: Use the context file with Copilot
gh copilot chat \
  --prompt "$(cat prompts/quality-analysis.md | sed 's/{code_block}/See context file below/')" \
  --file context_snapshot.md
```

### Option 2: Use Multiple --file Flags

`gh copilot chat` supports multiple `--file` flags to include multiple files:

```bash
# Include specific files
gh copilot chat \
  --prompt "$(cat prompts/quality-analysis.md | sed 's/{code_block}//')" \
  --file src/main.py \
  --file src/utils.py \
  --file src/models.py
```

### Option 3: Use Context from Context Agent Markdown

Extract code from the context agent's markdown output and include it in the prompt:

```bash
# Extract code sections from context
CONTEXT_CODE=$(grep -A 100 "## File Details" context_snapshot.md | head -5000)

# Replace placeholder
PROMPT=$(cat prompts/quality-analysis.md | sed "s/{code_block}/$CONTEXT_CODE/")

# Use with Copilot
gh copilot chat --prompt "$PROMPT"
```

### Option 4: Use Project Context Variables

In VS Code with Copilot Chat, you can use:
- `#file` - Current file
- `#project` - Project context
- Drag and drop files into chat

### Option 5: Create a Helper Script

Create a script that automatically includes all Python files:

```bash
#!/bin/bash
# quality-analysis-repo.sh

REPO_PATH=${1:-.}
PROMPT_FILE="prompts/quality-analysis.md"

# Get all Python files
FILES=$(find "$REPO_PATH" -name "*.py" -not -path "*/venv/*" -not -path "*/.git/*" | head -20)

# Build command
CMD="gh copilot chat --prompt \"\$(cat $PROMPT_FILE | sed 's/{code_block}/Analyze the following repository files:/')\""

# Add files
for file in $FILES; do
    CMD="$CMD --file $file"
done

eval $CMD
```

## Best Practices

### For Large Repositories

1. **Use Context Agent First**: Generate SBOM/context snapshot
2. **Select Key Files**: Don't include all files - focus on:
   - Main entry points
   - Core modules
   - Files with high complexity
3. **Use Summaries**: Include file summaries from context agent instead of full code
4. **Chunk Analysis**: Analyze files in groups (e.g., by module)

### For Small Repositories

You can include all files directly:

```bash
# Find all Python files (excluding venv, .git)
FILES=$(find . -name "*.py" -not -path "*/venv/*" -not -path "*/.git/*")

# Build Copilot command
CMD="gh copilot chat --prompt \"\$(cat prompts/quality-analysis.md)\""
for file in $FILES; do
    CMD="$CMD --file $file"
done

eval $CMD
```

## Integration with Quality Agent

The best approach is to combine both:

```bash
# 1. Run automated analysis
quality-agent /path/to/repo -o quality_report.md

# 2. Identify problematic files
PROBLEM_FILES=$(grep -B 5 "High cyclomatic complexity" quality_report.md | grep "File:" | cut -d: -f2)

# 3. Use Copilot for AI analysis on specific files
for file in $PROBLEM_FILES; do
    gh copilot chat \
      --prompt "$(cat prompts/quality-analysis.md | sed "s/{code_block}/Analyze this file:/")" \
      --file "$file"
done
```

## Example: Complete Workflow

```bash
#!/bin/bash
# Complete quality analysis workflow

REPO_PATH=${1:-.}

# Step 1: Generate context
echo "Generating context/SBOM..."
context-agent "$REPO_PATH" -o context_snapshot.md

# Step 2: Run automated analysis
echo "Running automated quality analysis..."
quality-agent "$REPO_PATH" --context context_snapshot.md -o quality_report.md

# Step 3: Extract top 5 most complex files
COMPLEX_FILES=$(grep "Max Complexity" quality_report.md | sort -t'|' -k3 -rn | head -5 | awk -F'|' '{print $2}' | tr -d '`')

# Step 4: Use Copilot for AI analysis on complex files
echo "Running Copilot analysis on complex files..."
for file in $COMPLEX_FILES; do
    echo "Analyzing: $file"
    gh copilot chat \
      --prompt "$(cat prompts/quality-analysis.md | sed "s/{code_block}/Analyze this file for quality issues:/")" \
      --file "$REPO_PATH/$file" \
      > "copilot_analysis_$(basename $file).md"
done
```

## Token Limits

Be aware that:
- `gh copilot chat` has token limits
- Including too many files may exceed limits
- Better to use context agent summaries + select key files
- Or analyze in batches

## Summary

**The `{code_block}` placeholder is NOT automatically replaced.** You must:

1. Either manually replace it with actual code
2. Or use `--file` flags to include files
3. Or use context agent output which already contains the code
4. Or create automation scripts to handle this

The recommended approach is to use the **Context Agent output** since it already organizes all the code in a structured format.

