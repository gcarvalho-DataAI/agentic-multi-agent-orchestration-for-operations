from __future__ import annotations

import os

import dotenv
from openai import OpenAI
from smolagents import OpenAIServerModel

from ..config import DEFAULT_MODEL_ID, DEFAULT_OPENAI_BASE_URL


def build_model() -> OpenAIServerModel:
    dotenv.load_dotenv()
    udacity_key = os.getenv("UDACITY_OPENAI_API_KEY", "")
    if udacity_key:
        os.environ["OPENAI_API_KEY"] = udacity_key

    client = OpenAI(
        base_url=DEFAULT_OPENAI_BASE_URL,
        api_key=udacity_key or os.getenv("OPENAI_API_KEY"),
    )
    return OpenAIServerModel(model_id=DEFAULT_MODEL_ID, client=client)
