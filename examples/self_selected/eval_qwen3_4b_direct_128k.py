# flake8: noqa
"""
Qwen3-4B Long Context Evaluation with 128k Context (YaRN Extended)

This script evaluates Qwen3-4B models on RULER 128k benchmark.

Prerequisites:
1. Start SGLang server with 128k YaRN extended context:
   python -m sglang.launch_server --model-path Qwen/Qwen3-4B \\
       --reasoning-parser qwen3 --port 8000 \\
       --json-model-override-args '{"rope_scaling":{"rope_type":"yarn","factor":4.0,"original_max_position_embeddings":32768}}'

2. Set environment variables:
   export OPENAI_API_KEY="EMPTY"

3. Run evaluation:
   python run.py examples/self_selected/eval_qwen3_4b_direct_128k.py
"""

from mmengine.config import read_base

from opencompass.partitioners import NaivePartitioner, NumWorkerPartitioner
from opencompass.runners import LocalRunner
from opencompass.tasks import OpenICLEvalTask, OpenICLInferTask

#######################################################################
#                          PART 0  Essential Configs                  #
#######################################################################
with read_base():
    # Datasets - RULER 128k only
    from opencompass.configs.datasets.ruler.ruler_128k_gen import \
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
    from opencompass.configs.summarizers.groups.ruler import \
        ruler_summary_groups

#######################################################################
#                          PART 1  Datasets List                      #
#######################################################################
datasets = ruler_datasets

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
        ['ruler_128k', 'score'],
        '',
        'Long Context Understanding (128k)',
        ['ruler_128k', 'score'],
    ],
    summary_groups=ruler_summary_groups,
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
work_dir = './outputs/qwen3_4b_direct_128k'

