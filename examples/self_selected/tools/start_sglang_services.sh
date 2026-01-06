#!/bin/bash
# SGLang Service Startup Script with tmux
# This script starts SGLang services for different configurations in tmux sessions

set -e

# Color output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

echo -e "${GREEN}=== Starting SGLang Services with tmux ===${NC}"

# Check if tmux is installed
if ! command -v tmux &> /dev/null; then
    echo -e "${RED}Error: tmux is not installed. Please install it first:${NC}"
    echo "  macOS: brew install tmux"
    echo "  Ubuntu/Debian: sudo apt-get install tmux"
    exit 1
fi

# Check if python and sglang are available
if ! command -v python &> /dev/null; then
    echo -e "${RED}Error: python is not found in PATH${NC}"
    exit 1
fi

# Function to check if port is in use
check_port() {
    local port=$1
    if lsof -Pi :$port -sTCP:LISTEN -t >/dev/null 2>&1 ; then
        echo -e "${YELLOW}Warning: Port $port is already in use${NC}"
        return 1
    fi
    return 0
}

# Function to start a service
start_service() {
    local session_name=$1
    local port=$2
    local model_path=$3
    local extra_args=$4
    
    # Check if session already exists
    if tmux has-session -t "$session_name" 2>/dev/null; then
        echo -e "${YELLOW}Session '$session_name' already exists. Killing it...${NC}"
        tmux kill-session -t "$session_name"
        sleep 2
    fi
    
    # Check if port is available
    if ! check_port $port; then
        echo -e "${RED}Cannot start service on port $port (already in use)${NC}"
        return 1
    fi
    
    # Build the command
    local cmd="python -m sglang.launch_server --model-path $model_path --reasoning-parser qwen3 --port $port"
    if [ -n "$extra_args" ]; then
        cmd="$cmd $extra_args"
    fi
    
    # Start tmux session
    echo -e "${GREEN}Starting $session_name on port $port...${NC}"
    tmux new-session -d -s "$session_name" "$cmd"
    
    echo -e "${GREEN}✓ Session '$session_name' started${NC}"
    echo "  View logs: tmux attach -t $session_name"
    echo "  Detach: Ctrl+B then D"
    echo ""
}

# Start 32k native configuration
echo -e "${GREEN}[1/2] Starting 32k Native Configuration...${NC}"
start_service "sglang_qwen3_4b_32k" 8000 "Qwen/Qwen3-4B" ""

# Wait a bit between starts
sleep 2

# Start 128k YaRN configuration
echo -e "${GREEN}[2/2] Starting 128k YaRN Configuration...${NC}"
start_service "sglang_qwen3_4b_128k" 8001 "Qwen/Qwen3-4B" \
    '--json-model-override-args '"'"'{"rope_scaling":{"rope_type":"yarn","factor":4.0,"original_max_position_embeddings":32768}}'"'"''

echo ""
echo -e "${GREEN}=== All services started ===${NC}"
echo ""
echo "Active tmux sessions:"
tmux ls 2>/dev/null || echo "  (none)"
echo ""
echo "Usage:"
echo "  List sessions:    tmux ls"
echo "  Attach to session: tmux attach -t <session-name>"
echo "  Kill session:     tmux kill-session -t <session-name>"
echo "  Kill all:         bash scripts/stop_sglang_services.sh"
echo ""
echo "Services:"
echo "  32k Native:  http://localhost:8000/v1  (session: sglang_qwen3_4b_32k)"
echo "  128k YaRN:   http://localhost:8001/v1  (session: sglang_qwen3_4b_128k)"
echo ""
echo -e "${YELLOW}Note: Services may take a few minutes to fully start and load models${NC}"
echo "      Check logs with: tmux attach -t <session-name>"
