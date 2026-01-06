from opencompass.models import OpenAISDK
from opencompass.utils.text_postprocessors import extract_non_reasoning_content

api_meta_template = dict(
    round=[
        dict(role='HUMAN', api_role='HUMAN'),
        dict(role='BOT', api_role='BOT', generate=True),
    ],
)

# Qwen3-4B is a hybrid thinking model that can switch between thinking and non-thinking modes
# via the enable_thinking parameter in extra_body

models = [
    # Qwen3-4B with thinking mode enabled
    dict(
        abbr='qwen3-4b-thinking',
        type=OpenAISDK,
        path='Qwen/Qwen3-4B',
        key='ENV',  # Read from OPENAI_API_KEY environment variable
        openai_api_base='http://localhost:8000/v1',
        meta_template=api_meta_template,
        query_per_second=1,
        batch_size=8,
        max_out_len=32768,
        max_seq_len=131072,
        temperature=0.6,
        top_p=0.95,
        top_k=20,
        retry=3,
        extra_body={
            'chat_template_kwargs': {'enable_thinking': True}
        },
        pred_postprocessor=dict(type=extract_non_reasoning_content),
    ),
    # Qwen3-4B with thinking mode disabled (non-thinking mode)
    dict(
        abbr='qwen3-4b-non-thinking',
        type=OpenAISDK,
        path='Qwen/Qwen3-4B',
        key='ENV',
        openai_api_base='http://localhost:8000/v1',
        meta_template=api_meta_template,
        query_per_second=1,
        batch_size=8,
        max_out_len=32768,
        max_seq_len=131072,
        temperature=0.7,
        top_p=0.8,
        top_k=20,
        retry=3,
        extra_body={
            'chat_template_kwargs': {'enable_thinking': False}
        },
    ),
]

