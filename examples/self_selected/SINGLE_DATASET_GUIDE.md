# Single Dataset Evaluation Guide

Quick reference for evaluating individual benchmarks.

## 🚀 Quick Examples

```bash
# List all available datasets
bash scripts/run_eval.sh --list-datasets

# Evaluate single dataset
bash scripts/run_eval.sh --dataset gpqa

# Evaluate multiple datasets
bash scripts/run_eval.sh --datasets "gpqa,mmlu_pro,ifeval"

# Math benchmarks
bash scripts/run_eval.sh --datasets "aime2024,aime2025,hmmt2025"

# Long context (auto-detects 128k requirement)
bash scripts/run_eval.sh --dataset ruler_128k
```

## 📊 Available Datasets

### Direct Evaluation (32k)

| Dataset ID | Name | Focus | Metrics |
|-----------|------|-------|---------|
| `gpqa` | GPQA Diamond | General Reasoning | Accuracy |
| `mmlu_pro` | MMLU Pro | Knowledge | Accuracy |
| `ifeval` | IFEval | Instruction Following | Strict/Loose Accuracy |
| `livecodebench` | LiveCodeBench v6 | Code Generation | Pass@1 |
| `scicode` | SciCode | Scientific Computing | Accuracy |
| `ruler_32k` | RULER 32k | Long Context (32k) | NIAH Score |

### Long Context (128k)

| Dataset ID | Name | Focus | Metrics |
|-----------|------|-------|---------|
| `ruler_128k` | RULER 128k | Ultra-long Context | NIAH Score |

**Note**: RULER 128k requires SGLang service on port 8001 with YaRN configuration.

### Math Verification (Symbolic)

| Dataset ID | Name | Focus | Evaluator |
|-----------|------|-------|-----------|
| `aime2024` | AIME 2024 | Math Competition | MATHVerify |
| `aime2025` | AIME 2025 | Math Competition | MATHVerify |
| `hmmt2025` | HMMT 2025 | Math Competition | MATHVerify |

**Note**: Math datasets use symbolic verification instead of LLM judges.

## 🔧 Advanced Usage

### Environment Variable Method

```bash
# Set dataset via environment variable
export EVAL_DATASET=gpqa
python run.py examples/self_selected/eval_qwen3_4b_single_dataset.py
```

### Context Length Control

```bash
# Default: Auto-detects from dataset requirements
bash scripts/run_eval.sh --dataset ruler_128k
# ➜ Automatically uses 128k context

# Explicit context specification
bash scripts/run_eval.sh --dataset ruler_128k --context 128k
```

### Multiple Dataset Workflow

```bash
# Step 1: Test with single dataset first
bash scripts/run_eval.sh --dataset gpqa

# Step 2: If successful, batch evaluate related datasets
bash scripts/run_eval.sh --datasets "gpqa,mmlu_pro,ifeval"

# Step 3: View results
ls -lh outputs/single_dataset/*/
```

## 📁 Output Structure

```
outputs/single_dataset/
├── gpqa/
│   ├── <timestamp>/
│   │   ├── predictions/
│   │   ├── results/
│   │   └── configs/
│   └── summary.txt
├── mmlu_pro/
│   └── ...
└── aime2024/
    └── ...
```

## 🎯 Use Cases

### 1. Quick Testing

Test a single benchmark before running full evaluation:

```bash
bash scripts/run_eval.sh --dataset gpqa
```

### 2. Debugging Model Performance

Isolate specific benchmark for troubleshooting:

```bash
bash scripts/run_eval.sh --dataset livecodebench
```

### 3. Selective Re-evaluation

Re-run specific benchmarks after model updates:

```bash
bash scripts/run_eval.sh --datasets "aime2024,aime2025"
```

### 4. Cost-Effective Testing

Test specific capabilities without full evaluation:

```bash
# Math only
bash scripts/run_eval.sh --datasets "aime2024,hmmt2025"

# Reasoning only
bash scripts/run_eval.sh --datasets "gpqa,scicode"

# Code only
bash scripts/run_eval.sh --dataset livecodebench
```

## ⚙️ Configuration Details

### Dataset Auto-Detection

The script automatically determines:
- **Type**: Direct evaluation vs Math verification
- **Context**: 32k vs 128k requirement
- **Port**: 8000 (32k) vs 8001 (128k)
- **Evaluator**: Standard vs MATHVerify

### SGLang Service Requirements

| Dataset | Port | Context | YaRN Required |
|---------|------|---------|---------------|
| All except ruler_128k | 8000 | 32k | ❌ |
| ruler_128k | 8001 | 128k | ✅ |

### Environment Variables

| Variable | Purpose | Example |
|----------|---------|---------|
| `EVAL_DATASET` | Specify dataset | `export EVAL_DATASET=gpqa` |
| `OPENAI_API_KEY` | API key (set to "EMPTY") | Auto-set by script |

## 🔍 Validation

### Check Available Datasets

```bash
bash scripts/run_eval.sh --list-datasets
```

Output:
```
╔════════════════════════════════════════════════════════╗
║  Available Datasets                                    ║
╚════════════════════════════════════════════════════════╝

Direct Evaluation (32k):
  gpqa          - GPQA Diamond (General Reasoning)
  mmlu_pro      - MMLU Pro (Knowledge)
  ifeval        - IFEval (Instruction Following)
  livecodebench - LiveCodeBench v6 (Code Generation)
  scicode       - SciCode (Scientific Computing)
  ruler_32k     - RULER 32k (Long Context)

Long Context (128k):
  ruler_128k    - RULER 128k (Ultra-long Context, requires YaRN)

Math Verification:
  aime2024      - AIME 2024 (Math Competition)
  aime2025      - AIME 2025 (Math Competition)
  hmmt2025      - HMMT 2025 (Math Competition)
```

### Verify Service Status

```bash
# Check 32k service
curl -s http://localhost:8000/health

# Check 128k service (for ruler_128k)
curl -s http://localhost:8001/health
```

## 🐛 Troubleshooting

### Issue: "Unknown dataset 'xxx'"

**Solution**: Run `--list-datasets` to see valid dataset names.

### Issue: "SGLang service not responding"

**Solutions**:
1. Start services: `bash scripts/start_sglang_services.sh`
2. Check tmux sessions: `tmux ls`
3. View logs: `tmux attach -t sglang_qwen3_4b_32k`

### Issue: ruler_128k fails with "context too long"

**Solutions**:
1. Ensure 128k service is running on port 8001
2. Check YaRN configuration in service startup
3. Verify `--context 128k` is set

### Issue: Math evaluation shows "0% accuracy"

**Check**:
1. Math verification libraries installed: `pip list | grep -E "(math_verify|latex2sympy2)"`
2. Model outputs include `\boxed{}` format
3. Evaluator is MATHVerifyEvaluator (not LLM judge)

## 📚 Related Documentation

- [Main README](README.md) - Complete documentation
- [Implementation Summary](IMPLEMENTATION_SUMMARY.md) - Technical details
- [OpenCompass Docs](https://opencompass.readthedocs.io/) - Framework reference

## 💡 Tips

1. **Start Small**: Test with one dataset before batch evaluation
2. **Check Services**: Always verify SGLang service status first
3. **Monitor Progress**: Use `tmux attach` to view real-time logs
4. **Save Results**: Results are preserved in separate directories per dataset
5. **Iterate Quickly**: Single dataset mode is perfect for rapid testing

## 🎓 Example Workflow

```bash
# Complete single dataset evaluation workflow

# Step 1: List datasets
bash scripts/run_eval.sh --list-datasets

# Step 2: Start services (if not running)
bash scripts/start_sglang_services.sh

# Step 3: Test single dataset
bash scripts/run_eval.sh --dataset gpqa

# Step 4: Check results
cat outputs/single_dataset/gpqa/summary.txt

# Step 5: If good, evaluate more
bash scripts/run_eval.sh --datasets "mmlu_pro,ifeval"

# Step 6: View all results
ls -lh outputs/single_dataset/*/
```

---

**Last Updated**: 2026-01-06
