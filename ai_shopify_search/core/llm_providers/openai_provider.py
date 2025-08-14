#!/usr/bin/env python3
import logging
from typing import List

import openai

from ..config import OPENAI_API_KEY, OPENAI_MODEL, EMBEDDING_MODEL_NAME
from ..llm_provider import LLMProvider

logger = logging.getLogger(__name__)


class OpenAIProvider(LLMProvider):
    def __init__(self):
        if not OPENAI_API_KEY:
            raise RuntimeError("OPENAI_API_KEY not configured")
        openai.api_key = OPENAI_API_KEY

        # Chat model for generation
        self.chat_model = OPENAI_MODEL if OPENAI_MODEL else "gpt-4o-mini"

        # Embedding model (keep aligned with 1536 dims to avoid DB changes)
        self.embedding_model = EMBEDDING_MODEL_NAME or "text-embedding-3-small"

    def embed_text(self, texts: List[str]) -> List[List[float]]:
        if not texts:
            return []
        resp = openai.embeddings.create(model=self.embedding_model, input=texts)
        return [d.embedding for d in resp.data]

    def generate_chat(self, messages: List[dict], temperature: float = 0.1, max_tokens: int = 256) -> str:
        resp = openai.chat.completions.create(
            model=self.chat_model,
            messages=messages,
            temperature=temperature,
            max_tokens=max_tokens,
        )
        return resp.choices[0].message.content


