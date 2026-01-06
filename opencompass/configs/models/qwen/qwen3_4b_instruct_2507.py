from opencompass.models import OpenAISDK

api_meta_template = dict(
    round=[
        dict(role='HUMAN', api_role='HUMAN'),
        dict(role='BOT', api_role='BOT', generate=True),
    ],
)

# Qwen3-4B-Instruct-2507 model
models = [
    dict(
        abbr='qwen3-4b-instruct-2507',
        type=OpenAISDK,
        path='Qwen/Qwen3-4B-Instruct-2507',
        key='ENV',  # The key will be obtained from $OPENAI_API_KEY
        openai_api_base='http://localhost:8000/v1',
        meta_template=api_meta_template,
        query_per_second=1,
        batch_size=8,
        max_out_len=8192,
        max_seq_len=32768,
        temperature=0.7,
        top_p=0.8,
        top_k=20,
        retry=3,
    ),
]

