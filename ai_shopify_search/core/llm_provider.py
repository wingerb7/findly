#!/usr/bin/env python3
"""
Unified LLM provider interface with simple fallback policy.

Usage:
- get_llm() → returns a singleton provider that exposes:
  - embed_text(texts: list[str]) -> list[list[float]]
  - generate_chat(messages: list[dict], temperature: float = 0.1, max_tokens: int = 256) -> str

Providers are configured via environment variables in core.config:
- LLM_PROVIDER_ORDER (comma separated, e.g. "openai,dummy")
- OPENAI_API_KEY, OPENAI_MODEL (for chat)
- EMBEDDING_MODEL_NAME (for embeddings)
"""

from __future__ import annotations

import logging
from typing import List, Optional

from .config import os as _os
from .config import OPENAI_API_KEY

logger = logging.getLogger(__name__)


class LLMProvider:
    """Abstract provider interface."""

    def embed_text(self, texts: List[str]) -> List[List[float]]:
        raise NotImplementedError

    def generate_chat(
        self,
        messages: List[dict],
        temperature: float = 0.1,
        max_tokens: int = 256,
    ) -> str:
        raise NotImplementedError


_provider_singleton: Optional[LLMProvider] = None


def _build_provider_chain() -> List[LLMProvider]:
    """Instantiate providers in configured order."""
    order = _os.getenv("LLM_PROVIDER_ORDER", "openai,dummy").split(",")
    providers: List[LLMProvider] = []

    for name in [n.strip().lower() for n in order if n.strip()]:
        try:
            if name == "openai":
                if not OPENAI_API_KEY:
                    logger.warning("OPENAI_API_KEY not set; skipping OpenAI provider")
                else:
                    from .llm_providers.openai_provider import OpenAIProvider

                    providers.append(OpenAIProvider())
            elif name == "dummy":
                from .llm_providers.dummy_provider import DummyProvider

                providers.append(DummyProvider())
            else:
                logger.warning(f"Unknown LLM provider '{name}', skipping")
        except Exception as e:
            logger.error(f"Failed to initialize provider '{name}': {e}")
            continue

    if not providers:
        # Always have a last-resort provider
        from .llm_providers.dummy_provider import DummyProvider

        providers.append(DummyProvider())

    return providers


class FallbackLLM(LLMProvider):
    """Chains multiple providers; falls back on error."""

    def __init__(self, providers: List[LLMProvider]):
        self.providers = providers

    def embed_text(self, texts: List[str]) -> List[List[float]]:
        last_error: Optional[Exception] = None
        for p in self.providers:
            try:
                return p.embed_text(texts)
            except Exception as e:  # pragma: no cover
                last_error = e
                logger.warning(f"embed_text failed on {p.__class__.__name__}: {e}")
                continue
        raise RuntimeError(f"All providers failed for embed_text: {last_error}")

    def generate_chat(
        self,
        messages: List[dict],
        temperature: float = 0.1,
        max_tokens: int = 256,
    ) -> str:
        last_error: Optional[Exception] = None
        for p in self.providers:
            try:
                return p.generate_chat(messages, temperature=temperature, max_tokens=max_tokens)
            except Exception as e:  # pragma: no cover
                last_error = e
                logger.warning(f"generate_chat failed on {p.__class__.__name__}: {e}")
                continue
        raise RuntimeError(f"All providers failed for generate_chat: {last_error}")


def get_llm() -> LLMProvider:
    global _provider_singleton
    if _provider_singleton is None:
        providers = _build_provider_chain()
        _provider_singleton = FallbackLLM(providers)
        logger.info(
            f"LLM provider chain initialized: {[p.__class__.__name__ for p in providers]}"
        )
    return _provider_singleton


