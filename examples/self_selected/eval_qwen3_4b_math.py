# flake8: noqa
"""
Qwen3-4B Math Verification Evaluation

This script evaluates Qwen3-4B models on math competition benchmarks.
Uses MATHVerifyEvaluator for accurate mathematical answer verification.

Includes: AIME 2024, AIME 2025, HMMT 2025

Prerequisites:
1. Install math verification dependencies:
   pip install math_verify latex2sympy2_extended

2. Start SGLang server:
   python -m sglang.launch_server --model-path Qwen/Qwen3-4B \\
       --reasoning-parser qwen3 --port 8000

3. Set environment variables:
   export OPENAI_API_KEY="EMPTY"

4. Run evaluation:
   python run.py examples/self_selected/eval_qwen3_4b_math.py
"""

from mmengine.config import read_base

from opencompass.partitioners import NaivePartitioner, NumWorkerPartitioner
from opencompass.runners import LocalRunner
from opencompass.tasks import OpenICLEvalTask, OpenICLInferTask
from opencompass.evaluator import MATHVerifyEvaluator

#######################################################################
#                          PART 0  Essential Configs                  #
#######################################################################
with read_base():
    # Datasets
    from opencompass.configs.datasets.aime2024.aime2024_0shot_nocot_genericllmeval_academic_gen import \
        aime2024_datasets
    from opencompass.configs.datasets.aime2025.aime2025_llmjudge_academic import \
        aime2025_datasets
    from opencompass.configs.datasets.hmmt2025.hmmt2025_gen import \
        hmmt2025_datasets
    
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
datasets = (
    aime2024_datasets +
    aime2025_datasets +
    hmmt2025_datasets
)

# Replace LLM judge evaluator with MATHVerifyEvaluator
for dataset in datasets:
    if 'eval_cfg' in dataset:
        # Replace evaluator with MATHVerifyEvaluator
        dataset['eval_cfg'] = dict(
            evaluator=dict(type=MATHVerifyEvaluator),
            pred_role='BOT',
        )
    
    # Configure max output length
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

#######################################################################
#                       PART 3  Dataset Summarizer                    #
#######################################################################
summarizer = dict(
    dataset_abbrs=[
        ['math_average', 'naive_average'],
        '',
        'Math Competition',
        ['aime2024', 'accuracy'],
        ['aime2025_repeat_32', 'accuracy'],
        ['hmmt2025', 'accuracy'],
    ],
    summary_groups=[
        {
            'name': 'math_average',
            'subsets': [
                ['aime2024', 'accuracy'],
                ['aime2025_repeat_32', 'accuracy'],
                ['hmmt2025', 'accuracy'],
            ],
        },
    ],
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
work_dir = './outputs/qwen3_4b_math'
