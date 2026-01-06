# Qwen3-4B Evaluation Project Structure

Complete file structure and implementation overview.

## 📁 Directory Structure

```
opencompass/
├── opencompass/
│   └── configs/
│       ├── models/
│       │   └── qwen/
│       │       ├── qwen3_4b.py                    # Mixed thinking model (2 configs)
│       │       ├── qwen3_4b_base.py               # Base model
│       │       ├── qwen3_4b_instruct_2507.py      # Instruction-tuned model
│       │       └── qwen3_4b_thinking_2507.py      # Dedicated thinking model
│       └── datasets/
│           └── hmmt2025/
│               └── hmmt2025_gen.py                # HMMT 2025 dataset config
│
└── examples/
    └── self_selected/
        ├── eval_qwen3_4b_direct_32k.py            # Standard evaluation (32k)
        ├── eval_qwen3_4b_direct_128k.py           # Long context (128k)
        ├── eval_qwen3_4b_math.py                  # Math verification
        ├── eval_qwen3_4b_single_dataset.py        # Single dataset evaluation ✨NEW
        ├── scripts/
        │   ├── start_sglang_services.sh           # Start SGLang with tmux
        │   ├── stop_sglang_services.sh            # Stop SGLang services
        │   ├── run_eval.sh                        # One-click evaluation launcher
        │   └── setup_env.sh                       # Environment setup with uv
        ├── README.md                              # Complete documentation (500+ lines)
        ├── SINGLE_DATASET_GUIDE.md                # Single dataset quick reference ✨NEW
        ├── IMPLEMENTATION_SUMMARY.md              # Implementation details
        └── PROJECT_STRUCTURE.md                   # This file
```

## 📊 File Statistics

- **Total Files**: 17
- **Python Scripts**: 8 (4 eval + 4 configs)
- **Shell Scripts**: 4 (automation)
- **Documentation**: 5 (README + guides)

## 🎯 Evaluation Scripts

### 1. Full Evaluation Suites

| Script | Context | Benchmarks | Output |
|--------|---------|------------|--------|
| `eval_qwen3_4b_direct_32k.py` | 32k | 6 datasets | `outputs/qwen3_4b_direct_32k/` |
| `eval_qwen3_4b_direct_128k.py` | 128k | RULER 128k | `outputs/qwen3_4b_direct_128k/` |
| `eval_qwen3_4b_math.py` | 32k | 3 math datasets | `outputs/qwen3_4b_math/` |

### 2. Single Dataset Evaluation ✨NEW

| Script | Context | Datasets | Output |
|--------|---------|----------|--------|
| `eval_qwen3_4b_single_dataset.py` | Auto-detect | All 10 datasets | `outputs/single_dataset/<name>/` |

**Features**:
- Environment variable driven (`EVAL_DATASET=gpqa`)
- Auto-detects dataset type (direct/math)
- Auto-selects context length (32k/128k)
- Supports batch evaluation via wrapper script

## 🔧 Automation Scripts

### Service Management

| Script | Purpose | tmux Sessions |
|--------|---------|---------------|
| `start_sglang_services.sh` | Launch SGLang APIs | 2 sessions (32k + 128k) |
| `stop_sglang_services.sh` | Stop all services | - |

### Evaluation Launcher

| Script | Modes | Parameters |
|--------|-------|------------|
| `run_eval.sh` | Full + Single | `--context`, `--eval-type`, `--dataset`, `--datasets` |

**Key Features**:
- Service health check before evaluation
- Auto-detection of context requirements
- Batch dataset support (`--datasets "name1,name2"`)
- Color-coded status output
- Detailed error reporting

### Environment Setup

| Script | Function | Dependencies |
|--------|----------|--------------|
| `setup_env.sh` | One-click setup | uv + OpenCompass + math_verify |

## 📚 Documentation

| File | Lines | Purpose |
|------|-------|---------|
| `README.md` | 500+ | Complete user guide with examples |
| `SINGLE_DATASET_GUIDE.md` | 300+ | Quick reference for single dataset eval ✨NEW |
| `IMPLEMENTATION_SUMMARY.md` | 250+ | Technical implementation details |
| `PROJECT_STRUCTURE.md` | This file | Project organization overview |

## 🎨 Model Configurations

All models configured for SGLang OpenAI API mode:

| File | Model Variant | Thinking Mode | Special Config |
|------|--------------|---------------|----------------|
| `qwen3_4b.py` | Qwen3-4B | ✅ + ❌ (both) | 2 configs in 1 file |
| `qwen3_4b_base.py` | Qwen3-4B-Base | ❌ | Foundation model |
| `qwen3_4b_instruct_2507.py` | Qwen3-4B-Instruct-2507 | ❌ | Instruction tuned |
| `qwen3_4b_thinking_2507.py` | Qwen3-4B-Thinking-2507 | ✅ | Dedicated reasoning |

**Common Settings**:
- API Base: `http://localhost:8000/v1` (32k) or `http://localhost:8001/v1` (128k)
- API Key: `ENV` (set to "EMPTY")
- Max out length: 32768 (thinking) or 8192 (non-thinking)
- Post-processor: `extract_non_reasoning_content` (thinking mode only)

## 📊 Dataset Coverage

### Direct Evaluation (6 datasets)

| Dataset | Config Source | Evaluator | Context |
|---------|--------------|-----------|---------|
| GPQA Diamond | `opencompass.configs.datasets.gpqa` | Standard | 32k |
| MMLU Pro | `opencompass.configs.datasets.mmlu_pro` | Standard | 32k |
| IFEval | `opencompass.configs.datasets.IFEval` | Standard | 32k |
| LiveCodeBench v6 | `opencompass.configs.datasets.livecodebench` | Standard | 32k |
| SciCode | `opencompass.configs.datasets.scicode` | Standard | 32k |
| RULER 32k | `opencompass.configs.datasets.ruler` | Standard | 32k |
| RULER 128k | `opencompass.configs.datasets.ruler` | Standard | 128k |

### Math Verification (3 datasets)

| Dataset | Config Source | Evaluator | Context |
|---------|--------------|-----------|---------|
| AIME 2024 | `opencompass.configs.datasets.aime2024` | MATHVerify | 32k |
| AIME 2025 | `opencompass.configs.datasets.aime2025` | MATHVerify | 32k |
| HMMT 2025 | **Custom** (`hmmt2025/hmmt2025_gen.py`) | MATHVerify | 32k |

**Note**: Math datasets use symbolic verification instead of LLM judges for accurate, deterministic evaluation.

## 🚀 Usage Patterns

### Pattern 1: Full Evaluation

```bash
# Setup once
bash scripts/setup_env.sh && source .venv/bin/activate
bash scripts/start_sglang_services.sh

# Run full suite
bash scripts/run_eval.sh --context 32k --eval-type direct   # 6 datasets
bash scripts/run_eval.sh --context 128k --eval-type long    # RULER 128k
bash scripts/run_eval.sh --eval-type math                   # 3 math datasets
```

### Pattern 2: Single Dataset Testing ✨NEW

```bash
# Quick test
bash scripts/run_eval.sh --dataset gpqa

# Batch evaluation
bash scripts/run_eval.sh --datasets "gpqa,mmlu_pro,ifeval"

# Math only
bash scripts/run_eval.sh --datasets "aime2024,aime2025"

# Long context
bash scripts/run_eval.sh --dataset ruler_128k  # Auto-uses 128k context
```

### Pattern 3: Manual Control

```bash
# Direct Python execution
export EVAL_DATASET=gpqa
python run.py examples/self_selected/eval_qwen3_4b_single_dataset.py

# Custom service management
tmux new -s my_sglang "python -m sglang.launch_server ..."
export OPENAI_API_KEY="EMPTY"
python run.py examples/self_selected/eval_qwen3_4b_direct_32k.py
```

## 🔍 Key Features

### ✨ Single Dataset Evaluation (NEW)

**Benefits**:
- **Fast**: Test individual benchmarks in minutes
- **Flexible**: Mix and match datasets via comma-separated list
- **Smart**: Auto-detects context length and evaluator type
- **Isolated**: Separate output directories per dataset
- **Cost-effective**: Test specific capabilities without full suite

**Use Cases**:
1. Rapid prototyping and debugging
2. Selective re-evaluation after model updates
3. Capability-specific testing (math, code, reasoning)
4. Quick validation before full benchmark run

### 🔄 Context Length Support

| Context | Port | YaRN | Datasets | Service Command |
|---------|------|------|----------|-----------------|
| 32k | 8000 | ❌ | All except ruler_128k | Standard launch |
| 128k | 8001 | ✅ | ruler_128k | With `--json-model-override-args` |

### 📊 Evaluation Types

| Type | Evaluator | Datasets | Cost |
|------|-----------|----------|------|
| Direct | Standard OpenCompass | GPQA, MMLU Pro, IFEval, LiveCodeBench, SciCode, RULER | Inference only |
| Math | MATHVerify (symbolic) | AIME 2024/2025, HMMT 2025 | Inference only (no LLM judge) |

### 🎯 Thinking Mode Support

| Model | Thinking Config | Sampling | Post-processor |
|-------|----------------|----------|----------------|
| qwen3-4b | Both modes | temp=0.6/0.7, top_p=0.95/0.8 | For thinking only |
| qwen3-4b-thinking-2507 | Yes | temp=0.6, top_p=0.95 | Yes |
| Others | No | temp=0.7, top_p=0.8 | No |

## 📈 Output Organization

```
outputs/
├── qwen3_4b_direct_32k/          # Full 32k evaluation
│   └── <timestamp>/
├── qwen3_4b_direct_128k/         # RULER 128k evaluation
│   └── <timestamp>/
├── qwen3_4b_math/                # Math verification
│   └── <timestamp>/
└── single_dataset/               # Single dataset outputs ✨NEW
    ├── gpqa/
    ├── mmlu_pro/
    ├── aime2024/
    └── ...
```

## 🛠️ Technical Stack

| Component | Technology | Version |
|-----------|-----------|---------|
| Inference Server | SGLang | Latest |
| Evaluation Framework | OpenCompass | Latest |
| Math Verification | math_verify + latex2sympy2_extended | Latest |
| Environment Manager | uv | Latest |
| Terminal Multiplexer | tmux | System |
| API Protocol | OpenAI Compatible | - |

## 📝 Configuration Highlights

### Environment Variables

```bash
OPENAI_API_KEY="EMPTY"           # Required for OpenAI SDK
EVAL_DATASET="gpqa"              # For single dataset mode
```

### SGLang Launch Parameters

**32k Native**:
```bash
python -m sglang.launch_server \
    --model-path Qwen/Qwen3-4B \
    --reasoning-parser qwen3 \
    --port 8000
```

**128k YaRN**:
```bash
python -m sglang.launch_server \
    --model-path Qwen/Qwen3-4B \
    --reasoning-parser qwen3 \
    --port 8001 \
    --json-model-override-args '{
        "rope_scaling": {
            "rope_type": "yarn",
            "factor": 4.0,
            "original_max_position_embeddings": 32768
        }
    }'
```

### OpenCompass Configuration

**Thinking Mode**:
```python
extra_body={
    'chat_template_kwargs': {
        'enable_thinking': True
    }
}
pred_postprocessor=dict(type=extract_non_reasoning_content)
```

**Math Verification**:
```python
eval_cfg=dict(
    evaluator=dict(type=MATHVerifyEvaluator),
    pred_role='BOT',
)
```

## 🔗 Dependencies

### Required Python Packages

- `opencompass` - Evaluation framework
- `sglang` - Inference server
- `mmengine` - Configuration management
- `math_verify` - Symbolic math verification
- `latex2sympy2_extended` - LaTeX to SymPy conversion

### System Requirements

- `tmux` - Terminal multiplexer
- `curl` - Service health checks
- `bash` - Script execution
- `uv` - Package management (auto-installed if missing)

## 📚 Documentation Cross-Reference

| Document | Best For |
|----------|----------|
| `README.md` | First-time setup and complete guide |
| `SINGLE_DATASET_GUIDE.md` | Quick reference for individual benchmarks |
| `IMPLEMENTATION_SUMMARY.md` | Technical implementation details |
| `PROJECT_STRUCTURE.md` | Project organization overview |

## 🎓 Learning Path

1. **Quick Start**: Read README Quick Start section
2. **Single Dataset**: Try `SINGLE_DATASET_GUIDE.md` examples
3. **Full Evaluation**: Run complete benchmark suites
4. **Customization**: Study `IMPLEMENTATION_SUMMARY.md`
5. **Advanced**: Modify configs and add new benchmarks

## 🔄 Version History

- **v1.0** (2026-01-06): Initial implementation with 3 evaluation scripts
- **v1.1** (2026-01-06): ✨ Added single dataset evaluation support

---

**Project Status**: ✅ Complete and Production Ready

**Last Updated**: 2026-01-06

