# Qwen3-4B Academic Evaluation Suite

A comprehensive evaluation suite for Qwen3-4B model series on academic benchmarks, featuring automated setup, service management, and one-click evaluation.

## 📋 Table of Contents

- [Overview](#overview)
- [Models](#models)
- [Benchmarks](#benchmarks)
- [Quick Start](#quick-start)
- [Detailed Usage](#detailed-usage)
- [Results](#results)
- [Troubleshooting](#troubleshooting)
- [Advanced Configuration](#advanced-configuration)
- [References](#references)

## 🎯 Overview

This evaluation suite tests 4 Qwen3-4B model variants across 10 major academic benchmarks:
- **6 Direct Evaluation Datasets**: GPQA, MMLU Pro, IFEval, LiveCodeBench v6, SciCode, RULER 32k
- **3 Math Competition Datasets**: AIME 2024, AIME 2025, HMMT 2025 (with MATHVerifyEvaluator)
- **1 Long Context Dataset**: RULER 128k (optional, with YaRN extension)

### Key Features

✅ **Automated Setup**: One-command environment configuration with uv  
✅ **Service Management**: tmux-based SGLang service orchestration  
✅ **Dual Context Modes**: 32k native and 128k YaRN-extended evaluation  
✅ **Math Verification**: Symbolic math evaluation without LLM judge  
✅ **Thinking Models**: Specialized support for reasoning models  

## 🤖 Models

### 1. Qwen3-4B (Mixed Thinking Model)
- **Path**: `Qwen/Qwen3-4B`
- **Modes**: Supports both thinking and non-thinking modes
- **Use Case**: Versatile model for complex reasoning and general tasks
- **Configurations**: 
  - `qwen3-4b-thinking` (temperature=0.6, top_p=0.95)
  - `qwen3-4b-non-thinking` (temperature=0.7, top_p=0.8)

### 2. Qwen3-4B-Base
- **Path**: `Qwen/Qwen3-4B-Base`
- **Mode**: Standard base model
- **Use Case**: Foundation model for fine-tuning

### 3. Qwen3-4B-Instruct-2507
- **Path**: `Qwen/Qwen3-4B-Instruct-2507`
- **Mode**: Instruction-tuned
- **Use Case**: General-purpose instruction following

### 4. Qwen3-4B-Thinking-2507
- **Path**: `Qwen/Qwen3-4B-Thinking-2507`
- **Mode**: Dedicated thinking model
- **Use Case**: Complex reasoning and problem-solving
- **Parameters**: temperature=0.6, top_p=0.95, max_out_len=32768

## 📊 Benchmarks

### Direct Evaluation (32k Native Context)

| Benchmark | Category | Description | Metrics |
|-----------|----------|-------------|---------|
| **GPQA Diamond** | General Reasoning | Graduate-level science questions | Accuracy |
| **MMLU Pro** | Knowledge | Advanced multi-task understanding | Naive Average |
| **IFEval** | Instruction Following | Instruction adherence testing | Prompt-level strict accuracy |
| **LiveCodeBench v6** | Code | Real-world code generation | pass@1 (6 repeats) |
| **SciCode** | Code | Scientific computing problems | Accuracy |
| **RULER 32k** | Long Context | Long-range understanding tasks | Score |

### Math Verification (MATHVerifyEvaluator)

| Benchmark | Category | Description | Evaluator |
|-----------|----------|-------------|-----------|
| **AIME 2024** | Math Competition | American Invitational Math Exam 2024 | Symbolic Math |
| **AIME 2025** | Math Competition | American Invitational Math Exam 2025 | Symbolic Math |
| **HMMT 2025** | Math Competition | Harvard-MIT Math Tournament 2025 | Symbolic Math |

### Long Context (128k YaRN Extended)

| Benchmark | Category | Description | Requirements |
|-----------|----------|-------------|--------------|
| **RULER 128k** | Long Context | Ultra-long context understanding | YaRN RoPE scaling |

## 🚀 Quick Start

### Method 1: Automated Setup (Recommended)

```bash
# 1. Navigate to evaluation directory
cd examples/self_selected

# 2. Setup environment (first time only)
bash tools/setup_env.sh
source .venv/bin/activate

# 3. Start SGLang services
bash tools/start_sglang_services.sh

# 4. Run evaluation
# Full evaluation suites
bash tools/run_eval.sh --context 32k --eval-type direct  # All direct benchmarks
bash tools/run_eval.sh --context 128k --eval-type long   # Long context
bash tools/run_eval.sh --eval-type math                  # Math verification

# OR evaluate single dataset (faster)
bash tools/run_eval.sh --dataset gpqa                    # Single benchmark
bash tools/run_eval.sh --datasets "gpqa,mmlu_pro"        # Multiple benchmarks

# 5. Stop services when done
bash tools/stop_sglang_services.sh
```

### Method 2: Manual Setup

```bash
# 1. Install dependencies
pip install -e .
pip install -r requirements.txt
pip install math_verify latex2sympy2_extended

# 2. Start SGLang server manually
# For 32k native:
python -m sglang.launch_server --model-path Qwen/Qwen3-4B \
    --reasoning-parser qwen3 --port 8000

# For 128k YaRN:
python -m sglang.launch_server --model-path Qwen/Qwen3-4B \
    --reasoning-parser qwen3 --port 8001 \
    --json-model-override-args '{"rope_scaling":{"rope_type":"yarn","factor":4.0,"original_max_position_embeddings":32768}}'

# 3. Set environment variables
export OPENAI_API_KEY="EMPTY"

# 4. Run evaluation
python run.py examples/self_selected/eval_qwen3_4b_direct_32k.py
# or
python run.py examples/self_selected/eval_qwen3_4b_direct_128k.py
# or
python run.py examples/self_selected/eval_qwen3_4b_math.py
```

## 📦 Data Preparation

Most datasets are automatically downloaded from Hugging Face. However, **HMMT 2025** requires manual data preparation:

### HMMT 2025 Dataset

1. Create the data directory:
   ```bash
   mkdir -p data/hmmt2025
   ```

2. Prepare the data file `data/hmmt2025/hmmt2025.jsonl` with the following format:
   ```json
   {"question": "Problem statement here...", "answer": "42"}
   {"question": "Another problem...", "answer": "\\frac{1}{2}"}
   ```

3. Each line should contain:
   - `question`: The math problem statement
   - `answer`: The expected answer (LaTeX format supported)

**Note**: Answers should be in a format that can be verified by MATHVerifyEvaluator (numerical values or LaTeX expressions).

## 📖 Detailed Usage

### Environment Setup

The `setup_env.sh` script:
- Installs [uv](https://github.com/astral-sh/uv) (ultra-fast Python package manager)
- Creates a virtual environment (`.venv`)
- Installs OpenCompass and all dependencies
- Installs math verification libraries

```bash
bash tools/setup_env.sh
source .venv/bin/activate
```

### Service Management

#### Starting Services

```bash
bash tools/start_sglang_services.sh
```

This creates two tmux sessions:
- `sglang_qwen3_4b_32k` on port 8000 (32k native)
- `sglang_qwen3_4b_128k` on port 8001 (128k YaRN)

#### Managing tmux Sessions

```bash
# List all sessions
tmux ls

# Attach to a session (view logs)
tmux attach -t sglang_qwen3_4b_32k

# Detach from session (Ctrl+B then D)
# Service continues running in background

# Kill a specific session
tmux kill-session -t sglang_qwen3_4b_32k

# Stop all services
bash tools/stop_sglang_services.sh
```

### Running Evaluations

#### Full Evaluation Suites

##### Standard Evaluation (32k)

Evaluates all models on 6 benchmarks with native 32k context:

```bash
bash tools/run_eval.sh --context 32k --eval-type direct
```

**Benchmarks**: GPQA, MMLU Pro, IFEval, LiveCodeBench v6, SciCode, RULER 32k

**Output**: `./outputs/qwen3_4b_direct_32k/`

#### Long Context Evaluation (128k)

Evaluates long-range understanding with YaRN-extended 128k context:

```bash
bash tools/run_eval.sh --context 128k --eval-type long
```

**Benchmarks**: RULER 128k

**Output**: `./outputs/qwen3_4b_direct_128k/`

#### Math Verification

Evaluates mathematical reasoning using symbolic verification:

```bash
bash tools/run_eval.sh --eval-type math
```

**Benchmarks**: AIME 2024, AIME 2025, HMMT 2025

**Output**: `./outputs/qwen3_4b_math/`

#### Single Dataset Evaluation

Evaluate individual benchmarks instead of full test suites:

```bash
# List available datasets
bash tools/run_eval.sh --list-datasets

# Evaluate single dataset
bash tools/run_eval.sh --dataset gpqa
bash tools/run_eval.sh --dataset mmlu_pro
bash tools/run_eval.sh --dataset aime2024

# For RULER 128k, specify context
bash tools/run_eval.sh --dataset ruler_128k --context 128k

# Evaluate multiple datasets (comma-separated)
bash tools/run_eval.sh --datasets "gpqa,mmlu_pro"
bash tools/run_eval.sh --datasets "aime2024,aime2025,hmmt2025"
```

**Available Datasets**:

*Direct Evaluation (32k)*:
- `gpqa` - GPQA Diamond (General Reasoning)
- `mmlu_pro` - MMLU Pro (Knowledge)
- `ifeval` - IFEval (Instruction Following)
- `livecodebench` - LiveCodeBench v6 (Code Generation)
- `scicode` - SciCode (Scientific Computing)
- `ruler_32k` - RULER 32k (Long Context)

*Long Context (128k)*:
- `ruler_128k` - RULER 128k (Ultra-long Context, requires YaRN)

*Math Verification*:
- `aime2024` - AIME 2024 (Math Competition)
- `aime2025` - AIME 2025 (Math Competition)
- `hmmt2025` - HMMT 2025 (Math Competition)

**Output**: `./outputs/single_dataset/<dataset_name>/`

**Use Cases**:
- Quick testing of specific benchmarks
- Debugging model performance on individual tasks
- Selective re-evaluation after model updates
- Cost-effective testing for specific capabilities

## 📈 Results

### Output Structure

```
outputs/
├── qwen3_4b_direct_32k/
│   ├── predictions/
│   ├── results/
│   ├── summary/
│   └── timestamp_summary.txt
├── qwen3_4b_direct_128k/
│   └── ...
└── qwen3_4b_math/
    └── ...
```

### Viewing Results

```bash
# View summary
cat ./outputs/qwen3_4b_direct_32k/summary.txt

# List all result files
ls -lh ./outputs/qwen3_4b_direct_32k/results/

# View detailed predictions
cat ./outputs/qwen3_4b_direct_32k/predictions/qwen3-4b-thinking/gpqa_diamond.json
```

## 🔧 Troubleshooting

### Common Issues

#### 1. Port Already in Use

```bash
# Find process using port 8000
lsof -ti:8000

# Kill the process
kill -9 $(lsof -ti:8000)

# Or use the stop script
bash tools/stop_sglang_services.sh
```

#### 2. SGLang Service Not Starting

Check logs in tmux session:

```bash
tmux attach -t sglang_qwen3_4b_32k
```

Common causes:
- Model not downloaded (check Hugging Face cache)
- Insufficient GPU memory
- CUDA/PyTorch version mismatch

#### 3. Math Verification Errors

Ensure dependencies are installed:

```bash
pip install math_verify latex2sympy2_extended
```

#### 4. Import Errors

Re-install OpenCompass:

```bash
cd /path/to/opencompass
pip install -e .
```

### tmux Quick Reference

```bash
# Create new session
tmux new -s session_name

# List sessions
tmux ls

# Attach to session
tmux attach -t session_name

# Detach from session: Ctrl+B then D

# Kill session
tmux kill-session -t session_name

# Scroll in tmux: Ctrl+B then [
# Exit scroll mode: q
```

## ⚙️ Advanced Configuration

### Adjusting Model Parameters

Edit model configuration files in `opencompass/configs/models/qwen/`:

```python
# qwen3_4b_thinking_2507.py
dict(
    abbr='qwen3-4b-thinking-2507',
    temperature=0.6,      # Lower = more deterministic
    top_p=0.95,           # Nucleus sampling threshold
    top_k=20,             # Top-K sampling
    max_out_len=32768,    # Maximum output tokens
    # ...
)
```

### Customizing Datasets

To add or remove datasets, edit evaluation scripts:

```python
# eval_qwen3_4b_direct_32k.py
datasets = (
    gpqa_datasets +
    mmlu_pro_datasets +
    # Add your custom dataset here
)
```

### Adjusting Parallelism

Edit evaluation scripts:

```python
# Inference parallelism
infer = dict(
    partitioner=dict(type=NumWorkerPartitioner, num_worker=8),  # Adjust workers
    runner=dict(
        type=LocalRunner,
        max_num_workers=16,  # Adjust max workers
        # ...
    ),
)
```

### Custom SGLang Arguments

Modify `start_sglang_services.sh`:

```bash
# Add custom arguments
python -m sglang.launch_server \
    --model-path Qwen/Qwen3-4B \
    --reasoning-parser qwen3 \
    --port 8000 \
    --tensor-parallel-size 2 \    # Add TP for multi-GPU
    --mem-fraction-static 0.85     # Adjust memory usage
```

## 📚 References

### Documentation

- **OpenCompass**: https://opencompass.org.cn/
- **Qwen3 Model Card**: https://huggingface.co/Qwen/Qwen3-4B
- **SGLang**: https://github.com/sgl-project/sglang
- **uv Package Manager**: https://github.com/astral-sh/uv

### Model Information

- **Qwen3-4B**: https://huggingface.co/Qwen/Qwen3-4B
- **Qwen3-4B-Base**: https://huggingface.co/Qwen/Qwen3-4B-Base
- **Qwen3-4B-Instruct-2507**: https://huggingface.co/Qwen/Qwen3-4B-Instruct-2507
- **Qwen3-4B-Thinking-2507**: https://huggingface.co/Qwen/Qwen3-4B-Thinking-2507

### Benchmarks

- **GPQA**: https://arxiv.org/abs/2311.12022
- **MMLU Pro**: https://huggingface.co/datasets/TIGER-Lab/MMLU-Pro
- **IFEval**: https://arxiv.org/abs/2311.07911
- **LiveCodeBench**: https://livecodebench.github.io/
- **RULER**: https://arxiv.org/abs/2404.06654
- **AIME**: https://www.maa.org/math-competitions/aime

### Tools

- **MATHVerifyEvaluator**: Symbolic mathematical verification
- **tmux**: Terminal multiplexer for service management
- **YaRN**: Yet another RoPE extensioN method

## 📝 Notes

### Model-Specific Considerations

1. **Thinking Models** (Qwen3-4B, Qwen3-4B-Thinking-2507):
   - Use lower temperature (0.6) for better reasoning
   - Require longer output length (32768 tokens)
   - Include thinking content extraction post-processing

2. **Non-Thinking Models** (Qwen3-4B-Base, Qwen3-4B-Instruct-2507):
   - Use standard temperature (0.7)
   - Can use shorter output length (8192 tokens)
   - No special post-processing needed

3. **Context Length**:
   - 32k native: Best for standard tasks, no performance degradation
   - 128k YaRN: For ultra-long context, may impact short-text performance

### Performance Tips

- Use multiple workers for faster evaluation
- Monitor GPU memory usage during long context evaluation
- Consider batch size based on available VRAM
- Use tmux to run multiple evaluations concurrently

### Skipped Benchmarks

The following benchmarks are not included due to lack of OpenCompass support:
- **BFCL** (Berkeley Function Calling Leaderboard)
- **AA-LCR**
- **Tau² Bench**
- **SWE-bench Verified**
- **Arena-Hard-v2** (only v1 supported)

These can be added in future updates.

## 🆘 Support

For issues and questions:
1. Check this README and troubleshooting section
2. Review OpenCompass documentation
3. Check tmux logs for service errors
4. Verify model downloads and GPU resources

## 📄 License

This evaluation suite follows OpenCompass and Qwen model licenses.

