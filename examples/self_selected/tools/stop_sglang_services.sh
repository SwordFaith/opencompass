#!/bin/bash
# SGLang Service Stop Script
# This script stops all SGLang tmux sessions

set -e

# Color output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

echo -e "${GREEN}=== Stopping SGLang Services ===${NC}"

# Function to kill a tmux session if it exists
kill_session() {
    local session_name=$1
    if tmux has-session -t "$session_name" 2>/dev/null; then
        echo -e "${GREEN}Stopping session: $session_name${NC}"
        tmux kill-session -t "$session_name"
        echo -e "${GREEN}✓ Session '$session_name' stopped${NC}"
    else
        echo -e "${YELLOW}Session '$session_name' not found (already stopped?)${NC}"
    fi
}

# Stop all SGLang sessions
kill_session "sglang_qwen3_4b_32k"
kill_session "sglang_qwen3_4b_128k"

echo ""
echo -e "${GREEN}=== All SGLang services stopped ===${NC}"
echo ""

# Show remaining tmux sessions
echo "Remaining tmux sessions:"
tmux ls 2>/dev/null || echo "  (none)"
