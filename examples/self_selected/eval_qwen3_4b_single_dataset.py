# flake8: noqa
"""
Qwen3-4B Single Dataset Evaluation

This script allows evaluating a single dataset for quick testing and debugging.

Usage:
    # Set the dataset via environment variable
    export EVAL_DATASET=gpqa
    python run.py examples/self_selected/eval_qwen3_4b_single_dataset.py
    
    # Or use the run_eval.sh script
    bash scripts/run_eval.sh --dataset gpqa
    bash scripts/run_eval.sh --dataset aime2024
    bash scripts/run_eval.sh --dataset ruler_128k --context 128k

Supported Datasets:
    Direct Evaluation:
        - gpqa: GPQA Diamond
        - mmlu_pro: MMLU Pro
        - ifeval: IFEval
        - livecodebench: LiveCodeBench v6
        - scicode: SciCode
        - ruler_32k: RULER 32k
        - ruler_128k: RULER 128k (requires 128k context)
    
    Math Verification:
        - aime2024: AIME 2024
        - aime2025: AIME 2025
        - hmmt2025: HMMT 2025
"""

import os
import sys
from mmengine.config import read_base

from opencompass.partitioners import NaivePartitioner, NumWorkerPartitioner
from opencompass.runners import LocalRunner
from opencompass.tasks import OpenICLEvalTask, OpenICLInferTask
from opencompass.evaluator import MATHVerifyEvaluator

# Dataset mapping configuration
DATASET_CONFIG = {
    # Direct evaluation datasets
    'gpqa': {
        'import': 'from opencompass.configs.datasets.gpqa.gpqa_openai_simple_evals_gen_5aeece import gpqa_datasets',
        'variable': 'gpqa_datasets',
        'type': 'direct',
        'context': '32k',
        'description': 'GPQA Diamond - General Reasoning',
    },
    'mmlu_pro': {
        'import': 'from opencompass.configs.datasets.mmlu_pro.mmlu_pro_0shot_cot_gen_08c1de import mmlu_pro_datasets',
        'variable': 'mmlu_pro_datasets',
        'type': 'direct',
        'context': '32k',
        'description': 'MMLU Pro - Knowledge',
    },
    'ifeval': {
        'import': 'from opencompass.configs.datasets.IFEval.IFEval_gen_353ae7 import ifeval_datasets',
        'variable': 'ifeval_datasets',
        'type': 'direct',
        'context': '32k',
        'description': 'IFEval - Instruction Following',
    },
    'livecodebench': {
        'import': 'from opencompass.configs.datasets.livecodebench.livecodebench_v6_academic import LCBCodeGeneration_dataset',
        'variable': '[LCBCodeGeneration_dataset]',
        'type': 'direct',
        'context': '32k',
        'description': 'LiveCodeBench v6 - Code Generation',
    },
    'scicode': {
        'import': 'from opencompass.configs.datasets.scicode.scicode_gen_085b98 import SciCode_datasets',
        'variable': 'SciCode_datasets',
        'type': 'direct',
        'context': '32k',
        'description': 'SciCode - Scientific Code',
    },
    'ruler_32k': {
        'import': 'from opencompass.configs.datasets.ruler.ruler_32k_gen import ruler_datasets',
        'variable': 'ruler_datasets',
        'type': 'direct',
        'context': '32k',
        'description': 'RULER 32k - Long Context Understanding',
    },
    'ruler_128k': {
        'import': 'from opencompass.configs.datasets.ruler.ruler_128k_gen import ruler_datasets',
        'variable': 'ruler_datasets',
        'type': 'direct',
        'context': '128k',
        'description': 'RULER 128k - Ultra-long Context Understanding',
    },
    # Math verification datasets
    'aime2024': {
        'import': 'from opencompass.configs.datasets.aime2024.aime2024_0shot_nocot_genericllmeval_academic_gen import aime2024_datasets',
        'variable': 'aime2024_datasets',
        'type': 'math',
        'context': '32k',
        'description': 'AIME 2024 - Math Competition',
    },
    'aime2025': {
        'import': 'from opencompass.configs.datasets.aime2025.aime2025_llmjudge_academic import aime2025_datasets',
        'variable': 'aime2025_datasets',
        'type': 'math',
        'context': '32k',
        'description': 'AIME 2025 - Math Competition',
    },
    'hmmt2025': {
        'import': 'from opencompass.configs.datasets.hmmt2025.hmmt2025_gen import hmmt2025_datasets',
        'variable': 'hmmt2025_datasets',
        'type': 'math',
        'context': '32k',
        'description': 'HMMT 2025 - Math Competition',
    },
}

# Get dataset from environment variable
EVAL_DATASET = os.environ.get('EVAL_DATASET', '').lower()

if not EVAL_DATASET:
    print("Error: EVAL_DATASET environment variable is not set!")
    print("\nUsage:")
    print("  export EVAL_DATASET=gpqa")
    print("  python run.py examples/self_selected/eval_qwen3_4b_single_dataset.py")
    print("\nOr use the wrapper script:")
    print("  bash scripts/run_eval.sh --dataset gpqa")
    print("\nAvailable datasets:")
    print("\n  Direct Evaluation:")
    for name, config in DATASET_CONFIG.items():
        if config['type'] == 'direct':
            print(f"    - {name:15} : {config['description']}")
    print("\n  Math Verification:")
    for name, config in DATASET_CONFIG.items():
        if config['type'] == 'math':
            print(f"    - {name:15} : {config['description']}")
    sys.exit(1)

if EVAL_DATASET not in DATASET_CONFIG:
    print(f"Error: Unknown dataset '{EVAL_DATASET}'")
    print("\nAvailable datasets:")
    for name in DATASET_CONFIG.keys():
        print(f"  - {name}")
    sys.exit(1)

dataset_config = DATASET_CONFIG[EVAL_DATASET]
print(f"Loading dataset: {EVAL_DATASET} ({dataset_config['description']})")

# Check context requirement
if dataset_config['context'] == '128k':
    print("⚠️  This dataset requires 128k context!")
    print("    Make sure SGLang is started with YaRN configuration on port 8001")

#######################################################################
#                          PART 0  Essential Configs                  #
#######################################################################
with read_base():
    # Import the specific dataset
    exec(dataset_config['import'])
    
    # Model configurations
    from opencompass.configs.models.qwen.qwen3_4b import \
        models as qwen3_4b_models
    from opencompass.configs.models.qwen.qwen3_4b_base import \
        models as qwen3_4b_base_models
    from opencompass.configs.models.qwen.qwen3_4b_instruct_2507 import \
        models as qwen3_4b_instruct_models
    from opencompass.configs.models.qwen.qwen3_4b_thinking_2507 import \
        models as qwen3_4b_thinking_models

#######################################################################
#                          PART 1  Datasets List                      #
#######################################################################
# Get the dataset variable dynamically
datasets = eval(dataset_config['variable'])

# For math datasets, replace evaluator with MATHVerifyEvaluator
if dataset_config['type'] == 'math':
    print("Configuring MATHVerifyEvaluator for math dataset...")
    for dataset in datasets:
        if 'eval_cfg' in dataset:
            dataset['eval_cfg'] = dict(
                evaluator=dict(type=MATHVerifyEvaluator),
                pred_role='BOT',
            )

# Configure max output length
for dataset in datasets:
    if 'infer_cfg' in dataset and 'inferencer' in dataset['infer_cfg']:
        if 'max_out_len' not in dataset['infer_cfg']['inferencer']:
            dataset['infer_cfg']['inferencer']['max_out_len'] = 32768

#######################################################################
#                          PART 2  Models List                        #
#######################################################################
models = (
    qwen3_4b_models +
    qwen3_4b_base_models +
    qwen3_4b_instruct_models +
    qwen3_4b_thinking_models
)

# Update API base for 128k datasets
if dataset_config['context'] == '128k':
    for model in models:
        if 'openai_api_base' in model:
            model['openai_api_base'] = 'http://localhost:8001/v1'

#######################################################################
#                       PART 3  Dataset Summarizer                    #
#######################################################################
summarizer = dict(
    dataset_abbrs='ALL',
)

#######################################################################
#                 PART 4  Inference/Evaluation Configuration         #
#######################################################################
# Inference with local runner
infer = dict(
    partitioner=dict(type=NumWorkerPartitioner, num_worker=8),
    runner=dict(
        type=LocalRunner,
        max_num_workers=16,
        retry=0,
        task=dict(type=OpenICLInferTask),
    ),
)

# Evaluation with local runner
eval = dict(
    partitioner=dict(type=NaivePartitioner, n=10),
    runner=dict(
        type=LocalRunner,
        max_num_workers=16,
        task=dict(type=OpenICLEvalTask)
    ),
)

#######################################################################
#                      PART 5  Utils Configuration                   #
#######################################################################
work_dir = f'./outputs/single_dataset/{EVAL_DATASET}'

print(f"\n{'='*60}")
print(f"Dataset: {EVAL_DATASET}")
print(f"Type: {dataset_config['type']}")
print(f"Context: {dataset_config['context']}")
print(f"Output: {work_dir}")
print(f"{'='*60}\n")
