from opencompass.openicl.icl_prompt_template import PromptTemplate
from opencompass.openicl.icl_retriever import ZeroRetriever
from opencompass.openicl.icl_inferencer import GenInferencer
from opencompass.datasets import CustomDataset
from opencompass.evaluator import MATHVerifyEvaluator

hmmt2025_reader_cfg = dict(input_columns=['question'], output_column='answer')

hmmt2025_infer_cfg = dict(
    prompt_template=dict(
        type=PromptTemplate,
        template=dict(
            round=[
                dict(
                    role='HUMAN',
                    prompt='{question}\nRemember to put your final answer within \\boxed{}.',
                ),
            ],
        ),
    ),
    retriever=dict(type=ZeroRetriever),
    inferencer=dict(type=GenInferencer),
)

hmmt2025_eval_cfg = dict(
    evaluator=dict(type=MATHVerifyEvaluator),
    pred_role='BOT',
)

hmmt2025_datasets = [
    dict(
        type=CustomDataset,
        abbr='hmmt2025',
        # Data file should be placed at: data/hmmt2025/hmmt2025.jsonl
        # Format: JSONL with 'question' and 'answer' fields
        path='data/hmmt2025/hmmt2025.jsonl',
        reader_cfg=hmmt2025_reader_cfg,
        infer_cfg=hmmt2025_infer_cfg,
        eval_cfg=hmmt2025_eval_cfg,
    )
]

