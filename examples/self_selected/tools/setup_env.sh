#!/bin/bash
# OpenCompass Environment Setup Script with uv
# This script sets up the Python environment and installs all dependencies

set -e

# Color output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

echo -e "${BLUE}╔════════════════════════════════════════════════════════╗${NC}"
echo -e "${BLUE}║  OpenCompass Environment Setup with uv                 ║${NC}"
echo -e "${BLUE}╚════════════════════════════════════════════════════════╝${NC}"
echo ""

# Get script directory and project root
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
PROJECT_ROOT="$( cd "$SCRIPT_DIR/../../.." && pwd )"

echo -e "${GREEN}Project root: $PROJECT_ROOT${NC}"
echo ""

# Check if uv is installed
echo -e "${GREEN}[1/6] Checking uv installation...${NC}"
if ! command -v uv &> /dev/null; then
    echo -e "${YELLOW}uv not found. Installing uv...${NC}"
    curl -LsSf https://astral.sh/uv/install.sh | sh
    
    # Add uv to PATH for current session
    export PATH="$HOME/.cargo/bin:$PATH"
    
    # Verify installation
    if ! command -v uv &> /dev/null; then
        echo -e "${RED}Error: Failed to install uv${NC}"
        echo "Please install manually: https://github.com/astral-sh/uv"
        exit 1
    fi
    echo -e "${GREEN}✓ uv installed successfully${NC}"
else
    echo -e "${GREEN}✓ uv is already installed${NC}"
    uv --version
fi
echo ""

# Create virtual environment
echo -e "${GREEN}[2/6] Creating virtual environment...${NC}"
cd "$PROJECT_ROOT"

if [ -d ".venv" ]; then
    echo -e "${YELLOW}Virtual environment already exists at .venv${NC}"
    read -p "Remove and recreate? (y/N) " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        rm -rf .venv
        echo -e "${GREEN}Creating new virtual environment...${NC}"
        uv venv .venv
    else
        echo -e "${YELLOW}Using existing virtual environment${NC}"
    fi
else
    uv venv .venv
fi
echo -e "${GREEN}✓ Virtual environment ready${NC}"
echo ""

# Activate virtual environment
echo -e "${GREEN}[3/6] Activating virtual environment...${NC}"
source .venv/bin/activate
echo -e "${GREEN}✓ Virtual environment activated${NC}"
echo ""

# Install OpenCompass in editable mode
echo -e "${GREEN}[4/6] Installing OpenCompass...${NC}"
uv pip install -e .
echo -e "${GREEN}✓ OpenCompass installed${NC}"
echo ""

# Install requirements
echo -e "${GREEN}[5/6] Installing dependencies...${NC}"

# Check if requirements files exist
if [ -f "requirements.txt" ]; then
    echo "Installing base requirements..."
    uv pip install -r requirements.txt
fi

if [ -f "requirements/runtime.txt" ]; then
    echo "Installing runtime requirements..."
    uv pip install -r requirements/runtime.txt
fi

echo -e "${GREEN}✓ Dependencies installed${NC}"
echo ""

# Install math verification dependencies
echo -e "${GREEN}[6/6] Installing math verification dependencies...${NC}"
uv pip install math_verify latex2sympy2_extended
echo -e "${GREEN}✓ Math verification dependencies installed${NC}"
echo ""

# Optional: Install SGLang (commented out by default)
# Uncomment if you want to install SGLang in the same environment
# echo -e "${GREEN}[Optional] Installing SGLang...${NC}"
# uv pip install "sglang[all]>=0.4.6.post1"
# echo -e "${GREEN}✓ SGLang installed${NC}"
# echo ""

# Summary
echo ""
echo -e "${BLUE}╔════════════════════════════════════════════════════════╗${NC}"
echo -e "${BLUE}║  Setup Complete!                                       ║${NC}"
echo -e "${BLUE}╚════════════════════════════════════════════════════════╝${NC}"
echo ""
echo -e "${GREEN}Environment is ready to use!${NC}"
echo ""
echo "Activation:"
echo "  source .venv/bin/activate"
echo ""
echo "Next steps:"
echo "  1. Start SGLang services:"
echo "     cd examples/self_selected"
echo "     bash scripts/start_sglang_services.sh"
echo ""
echo "  2. Run evaluation:"
echo "     bash scripts/run_eval.sh --context 32k --eval-type direct"
echo ""
echo "  3. Stop services when done:"
echo "     bash scripts/stop_sglang_services.sh"
echo ""
echo "For more information, see: examples/self_selected/README.md"
