#!/usr/bin/env python3
from typing import List

from ..llm_provider import LLMProvider


class DummyProvider(LLMProvider):
    def embed_text(self, texts: List[str]) -> List[List[float]]:
        # Return zero-vectors with 1536 dims for compatibility
        return [[0.0] * 1536 for _ in texts]

    def generate_chat(self, messages: List[dict], temperature: float = 0.1, max_tokens: int = 256) -> str:
        return ""


