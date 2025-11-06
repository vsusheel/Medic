#!/bin/bash
# Helper script to run quality analysis with entire repository

REPO_PATH=${1:-.}
PROMPT_FILE="prompts/quality-analysis.md"

if [ ! -f "$PROMPT_FILE" ]; then
    echo "Error: Prompt file not found: $PROMPT_FILE"
    exit 1
fi

# Check if context snapshot exists
if [ -f "context_snapshot.md" ]; then
    echo "Using existing context snapshot..."
    gh copilot chat \
      --prompt "$(cat $PROMPT_FILE | sed 's/{code_block}/See context file for complete repository code:/')" \
      --file context_snapshot.md
else
    echo "No context snapshot found. Including all Python files..."
    
    # Find Python files (exclude common dirs)
    FILES=$(find "$REPO_PATH" -name "*.py" \
        -not -path "*/venv/*" \
        -not -path "*/.venv/*" \
        -not -path "*/.git/*" \
        -not -path "*/__pycache__/*" \
        -not -path "*/.pytest_cache/*" | head -20)
    
    if [ -z "$FILES" ]; then
        echo "No Python files found in $REPO_PATH"
        exit 1
    fi
    
    # Build command
    CMD="gh copilot chat --prompt \"\$(cat $PROMPT_FILE | sed 's/{code_block}/Analyze the following repository files:/')\""
    
    for file in $FILES; do
        CMD="$CMD --file \"$file\""
    done
    
    echo "Running Copilot with $(echo $FILES | wc -w) files..."
    eval $CMD
fi
