#!/bin/bash
# One-Click Evaluation Script for Qwen3-4B Models
# This script runs evaluation with proper configuration

set -e

# Color output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Default values
MODEL="qwen3-4b"
CONTEXT="32k"
EVAL_TYPE="direct"
PORT="8000"
DATASET=""
DATASETS=""

# Function to show usage
usage() {
    echo "Usage: $0 [OPTIONS]"
    echo ""
    echo "Options:"
    echo "  --model MODEL        Model name (default: qwen3-4b)"
    echo "  --context CONTEXT    Context length: 32k or 128k (default: 32k)"
    echo "  --eval-type TYPE     Evaluation type: direct, long, or math (default: direct)"
    echo "  --dataset NAME       Evaluate single dataset"
    echo "  --datasets LIST      Evaluate multiple datasets (comma-separated)"
    echo "  --list-datasets      List all available datasets"
    echo "  --help               Show this help message"
    echo ""
    echo "Examples:"
    echo "  # Full evaluations"
    echo "  $0 --context 32k --eval-type direct    # Standard evaluation with 32k context"
    echo "  $0 --context 128k --eval-type long     # Long context evaluation with 128k"
    echo "  $0 --eval-type math                    # Math verification evaluation"
    echo ""
    echo "  # Single dataset evaluations"
    echo "  $0 --dataset gpqa                      # Evaluate only GPQA"
    echo "  $0 --dataset mmlu_pro                  # Evaluate only MMLU Pro"
    echo "  $0 --dataset ruler_128k --context 128k # Evaluate RULER 128k"
    echo ""
    echo "  # Multiple datasets"
    echo "  $0 --datasets \"gpqa,mmlu_pro\"          # Evaluate GPQA and MMLU Pro"
    echo "  $0 --datasets \"aime2024,aime2025\"      # Evaluate AIME 2024 and 2025"
    exit 1
}

# Function to list available datasets
list_datasets() {
    echo -e "${BLUE}╔════════════════════════════════════════════════════════╗${NC}"
    echo -e "${BLUE}║  Available Datasets                                    ║${NC}"
    echo -e "${BLUE}╚════════════════════════════════════════════════════════╝${NC}"
    echo ""
    echo -e "${GREEN}Direct Evaluation (32k):${NC}"
    echo "  gpqa          - GPQA Diamond (General Reasoning)"
    echo "  mmlu_pro      - MMLU Pro (Knowledge)"
    echo "  ifeval        - IFEval (Instruction Following)"
    echo "  livecodebench - LiveCodeBench v6 (Code Generation)"
    echo "  scicode       - SciCode (Scientific Computing)"
    echo "  ruler_32k     - RULER 32k (Long Context)"
    echo ""
    echo -e "${GREEN}Long Context (128k):${NC}"
    echo "  ruler_128k    - RULER 128k (Ultra-long Context, requires YaRN)"
    echo ""
    echo -e "${GREEN}Math Verification:${NC}"
    echo "  aime2024      - AIME 2024 (Math Competition)"
    echo "  aime2025      - AIME 2025 (Math Competition)"
    echo "  hmmt2025      - HMMT 2025 (Math Competition)"
    echo ""
    exit 0
}

# Parse arguments
while [[ $# -gt 0 ]]; do
    case $1 in
        --model)
            MODEL="$2"
            shift 2
            ;;
        --context)
            CONTEXT="$2"
            shift 2
            ;;
        --eval-type)
            EVAL_TYPE="$2"
            shift 2
            ;;
        --dataset)
            DATASET="$2"
            shift 2
            ;;
        --datasets)
            DATASETS="$2"
            shift 2
            ;;
        --list-datasets)
            list_datasets
            ;;
        --help|-h)
            usage
            ;;
        *)
            echo -e "${RED}Error: Unknown parameter: $1${NC}"
            usage
            ;;
    esac
done

# Determine evaluation mode
IS_SINGLE_DATASET=false
if [[ -n "$DATASET" || -n "$DATASETS" ]]; then
    IS_SINGLE_DATASET=true
    
    # Merge single and multiple dataset args
    if [[ -n "$DATASET" ]]; then
        DATASETS="$DATASET"
    fi
    
    # Auto-detect context for ruler_128k
    if [[ "$DATASETS" == *"ruler_128k"* ]]; then
        CONTEXT="128k"
        echo -e "${YELLOW}Auto-detected context: 128k (required for ruler_128k)${NC}"
    fi
fi

# Validate context
if [[ "$CONTEXT" != "32k" && "$CONTEXT" != "128k" ]]; then
    echo -e "${RED}Error: Invalid context '$CONTEXT'. Must be: 32k or 128k${NC}"
    exit 1
fi

# Validate eval type (only for full evaluation mode)
if [[ "$IS_SINGLE_DATASET" == false ]]; then
    if [[ "$EVAL_TYPE" != "direct" && "$EVAL_TYPE" != "long" && "$EVAL_TYPE" != "math" ]]; then
        echo -e "${RED}Error: Invalid eval-type '$EVAL_TYPE'. Must be: direct, long, or math${NC}"
        exit 1
    fi
fi

# Set port based on context
if [[ "$CONTEXT" == "128k" ]]; then
    PORT="8001"
fi

# Set eval script and name
if [[ "$IS_SINGLE_DATASET" == true ]]; then
    EVAL_SCRIPT="examples/self_selected/eval_qwen3_4b_single_dataset.py"
    EVAL_NAME="Single Dataset Evaluation"
elif [[ "$EVAL_TYPE" == "math" ]]; then
    EVAL_SCRIPT="examples/self_selected/eval_qwen3_4b_math.py"
    EVAL_NAME="Math Verification"
elif [[ "$EVAL_TYPE" == "long" || "$CONTEXT" == "128k" ]]; then
    EVAL_SCRIPT="examples/self_selected/eval_qwen3_4b_direct_128k.py"
    EVAL_NAME="Long Context (128k)"
else
    EVAL_SCRIPT="examples/self_selected/eval_qwen3_4b_direct_32k.py"
    EVAL_NAME="Standard Evaluation (32k)"
fi

# Print configuration
echo -e "${BLUE}╔════════════════════════════════════════════════════════╗${NC}"
echo -e "${BLUE}║  Qwen3-4B Evaluation Script                            ║${NC}"
echo -e "${BLUE}╚════════════════════════════════════════════════════════╝${NC}"
echo ""
echo -e "${GREEN}Configuration:${NC}"
echo "  Model:        $MODEL"
echo "  Context:      $CONTEXT"
if [[ "$IS_SINGLE_DATASET" == true ]]; then
    echo "  Dataset(s):   $DATASETS"
else
    echo "  Eval Type:    $EVAL_TYPE"
fi
echo "  Eval Script:  $EVAL_SCRIPT"
echo "  Description:  $EVAL_NAME"
echo ""

# Check if service is running
echo -e "${GREEN}Checking SGLang service on port $PORT...${NC}"
if ! curl -s http://localhost:$PORT/health > /dev/null 2>&1; then
    echo -e "${YELLOW}Warning: SGLang service not responding on port $PORT${NC}"
    echo -e "${YELLOW}Make sure to start the service first:${NC}"
    echo "  bash scripts/start_sglang_services.sh"
    echo ""
    read -p "Continue anyway? (y/N) " -n 1 -r
    echo
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        echo "Aborted."
        exit 1
    fi
fi

# Set environment variables
export OPENAI_API_KEY="EMPTY"

# Change to project root
cd "$(dirname "$0")/../../.."

echo ""
echo -e "${GREEN}=== Starting Evaluation ===${NC}"
echo ""

# Run evaluation
if [[ "$IS_SINGLE_DATASET" == true ]]; then
    # Single/multiple dataset evaluation
    IFS=',' read -ra DATASET_ARRAY <<< "$DATASETS"
    SUCCESS=true
    
    for ds in "${DATASET_ARRAY[@]}"; do
        ds=$(echo "$ds" | xargs)  # Trim whitespace
        echo ""
        echo -e "${BLUE}═══════════════════════════════════════════════════════${NC}"
        echo -e "${BLUE}  Evaluating: $ds${NC}"
        echo -e "${BLUE}═══════════════════════════════════════════════════════${NC}"
        echo ""
        
        if EVAL_DATASET="$ds" python run.py "$EVAL_SCRIPT"; then
            echo -e "${GREEN}✓ Dataset '$ds' completed successfully${NC}"
        else
            echo -e "${RED}✗ Dataset '$ds' failed${NC}"
            SUCCESS=false
        fi
    done
    
    echo ""
    if [[ "$SUCCESS" == true ]]; then
        echo -e "${GREEN}╔════════════════════════════════════════════════════════╗${NC}"
        echo -e "${GREEN}║  All evaluations completed successfully!              ║${NC}"
        echo -e "${GREEN}╚════════════════════════════════════════════════════════╝${NC}"
        
        echo ""
        echo -e "${GREEN}Results saved to:${NC}"
        for ds in "${DATASET_ARRAY[@]}"; do
            ds=$(echo "$ds" | xargs)
            echo "  ./outputs/single_dataset/$ds/"
        done
    else
        echo -e "${RED}╔════════════════════════════════════════════════════════╗${NC}"
        echo -e "${RED}║  Some evaluations failed!                              ║${NC}"
        echo -e "${RED}╚════════════════════════════════════════════════════════╝${NC}"
        exit 1
    fi
else
    # Full evaluation
    if python run.py "$EVAL_SCRIPT"; then
        echo ""
        echo -e "${GREEN}╔════════════════════════════════════════════════════════╗${NC}"
        echo -e "${GREEN}║  Evaluation completed successfully!                    ║${NC}"
        echo -e "${GREEN}╚════════════════════════════════════════════════════════╝${NC}"
        echo ""
        
        # Determine output directory
        if [[ "$EVAL_TYPE" == "math" ]]; then
            OUTPUT_DIR="./outputs/qwen3_4b_math"
        elif [[ "$CONTEXT" == "128k" ]]; then
            OUTPUT_DIR="./outputs/qwen3_4b_direct_128k"
        else
            OUTPUT_DIR="./outputs/qwen3_4b_direct_32k"
        fi
        
        echo -e "${GREEN}Results saved to: $OUTPUT_DIR${NC}"
        echo ""
        echo "View results:"
        echo "  ls -lh $OUTPUT_DIR/"
        
        # Show summary if available
        if [ -f "$OUTPUT_DIR/summary.txt" ]; then
            echo ""
            echo "Summary:"
            cat "$OUTPUT_DIR/summary.txt"
        fi
    else
        echo ""
        echo -e "${RED}╔════════════════════════════════════════════════════════╗${NC}"
        echo -e "${RED}║  Evaluation failed!                                    ║${NC}"
        echo -e "${RED}╚════════════════════════════════════════════════════════╝${NC}"
        echo ""
        echo "Please check the error messages above."
        exit 1
    fi
fi
