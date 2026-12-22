# from dotenv import load_dotenv
# from litellm import Router
# import os
# import asyncio
# import sys

# load_dotenv()

# # Define Available models:

# model_list=[
#     {
#         "model_name": "primary_model",
#         "litellm_params":{
#             "model":"openai/gpt-4o-mini",
#             "api_key":os.getenv("OPENAI_API_KEY")
#         }
#     },
#     {

#     "model_name": "secondary_model",
#     "litellm_params":{
#         "model": "gemini/gemini-flash-latest",
#         "api_key":os.getenv("GEMINI_API_KEY")
    
#     }
#     }

# ]

# # COnfigure the ROuter

# router = Router(
#     model_list = model_list,
#     num_retries=2,
#     fallbacks=[
#         {"primary_model":["backup_model"]}
#     ]
# )

# response = router.completion(
#         model="primary_model",
#     messages=[
#         {
#             "role": "user",
#             "content": "Explain Agentic RAG in simple terms."
#         }
#     ]
# )

# print("Model:", response.model)
# print("Response:", response.choices[0].message.content)

import os

from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

client = OpenAI(
    base_url="http://127.0.0.1:4000/v1",
    api_key=os.environ["LITELLM_MASTER_KEY"],
    max_retries=0
)

response = client.chat.completions.create(
    model="primary_model",
    messages=[
        {
            "role": "user",
            "content": "Explain Agentic RAG in simple terms."
        }
    ]
)

print("Model:", response.model)
print("Response:", response.choices[0].message.content)