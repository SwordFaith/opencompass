# flake8: noqa
"""
Qwen3-4B Direct Evaluation with 32k Context (Native)

This script evaluates Qwen3-4B models on standard benchmarks without LLM judge.
Includes: GPQA, MMLU Pro, IFEval, LiveCodeBench v6, SciCode, and RULER 32k.

Prerequisites:
1. Start SGLang server with 32k native context:
   python -m sglang.launch_server --model-path Qwen/Qwen3-4B \\
       --reasoning-parser qwen3 --port 8000

2. Set environment variables:
   export OPENAI_API_KEY="EMPTY"

3. Run evaluation:
   python run.py examples/self_selected/eval_qwen3_4b_direct_32k.py
"""

from mmengine.config import read_base

from opencompass.partitioners import NaivePartitioner, NumWorkerPartitioner
from opencompass.runners import LocalRunner
from opencompass.tasks import OpenICLEvalTask, OpenICLInferTask

#######################################################################
#                          PART 0  Essential Configs                  #
#######################################################################
with read_base():
    # Datasets
    from opencompass.configs.datasets.gpqa.gpqa_openai_simple_evals_gen_5aeece import \
        gpqa_datasets
    from opencompass.configs.datasets.mmlu_pro.mmlu_pro_0shot_cot_gen_08c1de import \
        mmlu_pro_datasets
    from opencompass.configs.datasets.IFEval.IFEval_gen_353ae7 import \
        ifeval_datasets
    from opencompass.configs.datasets.livecodebench.livecodebench_v6_academic import \
        LCBCodeGeneration_dataset
    from opencompass.configs.datasets.scicode.scicode_gen_085b98 import \
        SciCode_datasets
    from opencompass.configs.datasets.ruler.ruler_32k_gen import \
        ruler_datasets
    
    # Model configurations
    from opencompass.configs.models.qwen.qwen3_4b import \
        models as qwen3_4b_models
    from opencompass.configs.models.qwen.qwen3_4b_base import \
        models as qwen3_4b_base_models
    from opencompass.configs.models.qwen.qwen3_4b_instruct_2507 import \
        models as qwen3_4b_instruct_models
    from opencompass.configs.models.qwen.qwen3_4b_thinking_2507 import \
        models as qwen3_4b_thinking_models
    
    # Summary groups
    from opencompass.configs.summarizers.groups.mmlu_pro import \
        mmlu_pro_summary_groups
    from opencompass.configs.summarizers.groups.scicode import \
        scicode_summary_groups
    from opencompass.configs.summarizers.groups.ruler import \
        ruler_summary_groups

#######################################################################
#                          PART 1  Datasets List                      #
#######################################################################
datasets = (
    gpqa_datasets +
    mmlu_pro_datasets +
    ifeval_datasets +
    [LCBCodeGeneration_dataset] +
    SciCode_datasets +
    ruler_datasets
)

# Configure max output length for all datasets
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

#######################################################################
#                       PART 3  Dataset Summarizer                    #
#######################################################################
summarizer = dict(
    dataset_abbrs=[
        ['direct_average', 'naive_average'],
        '',
        'General Reasoning',
        ['GPQA_diamond', 'accuracy'],
        '',
        'Knowledge',
        ['mmlu_pro', 'naive_average'],
        '',
        'Instruction Following',
        ['IFEval', 'Prompt-level-strict-accuracy'],
        '',
        'Code',
        ['lcb_code_generation_repeat_6', 'pass@1'],
        ['SciCode', 'accuracy'],
        '',
        'Long Context',
        ['ruler_32k', 'score'],
    ],
    summary_groups=[
        {
            'name': 'direct_average',
            'subsets': [
                ['GPQA_diamond', 'accuracy'],
                ['mmlu_pro', 'naive_average'],
                ['IFEval', 'Prompt-level-strict-accuracy'],
                ['lcb_code_generation_repeat_6', 'pass@1'],
                ['SciCode', 'accuracy'],
                ['ruler_32k', 'score'],
            ],
        },
    ] + mmlu_pro_summary_groups + scicode_summary_groups + ruler_summary_groups,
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
work_dir = './outputs/qwen3_4b_direct_32k'
