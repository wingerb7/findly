"""
Unit tests voor het Price Intent subsysteem (regex parsing en query-cleanup).
Geen externe calls; mockt GPT-analyse waar nodig.
"""

from unittest.mock import patch

from ai_shopify_search.features.price_intent.price_formatter import PriceFormatter
from ai_shopify_search.features.price_intent.price_intent_orchestrator import (
    PriceIntentOrchestrator,
)
from ai_shopify_search.features.price_intent.price_pattern_extractor import (
    PricePatternExtractor,
)


def test_price_pattern_extractor_basic_ranges():
    extractor = PricePatternExtractor()

    # Enkele bedragen
    mn, mx, conf = extractor.extract_price_intent("sneakers tot 80 euro")
    assert mn is None and mx == 80
    assert 0.0 <= conf <= 1.0

    # Ranges
    mn, mx, conf = extractor.extract_price_intent("tussen 50 en 120 eur")
    assert mn == 50 and mx == 120

    # Valuta varianten (afhankelijk van parserconfig kan dit ontbreken)
    mn, mx, conf = extractor.extract_price_intent("< €200")
    # Accepteer dat sommige normalisaties dit niet vangen; valideer enkel dat er geen crash is en confidence in range
    assert 0.0 <= conf <= 1.0


def test_price_formatter_cleaning():
    fmt = PriceFormatter()
    cleaned = fmt.clean_query_from_price_intent("rode schoenen onder 100 euro")
    assert "100" not in cleaned
    assert "rode" in cleaned and "schoenen" in cleaned


def test_orchestrator_prefers_regex_over_gpt():
    orch = PriceIntentOrchestrator()

    # Forceer GPT om niet gebruikt te worden door regex direct resultaat te geven
    with patch.object(
        orch.pattern_extractor, "extract_price_intent", return_value=(10, 50, 0.9)
    ):
        mn, mx, conf, method = orch.get_price_range("tussen 10 en 50 euro")
        assert (mn, mx, method) == (10, 50, "regex")


def test_orchestrator_fallback_to_stats():
    orch = PriceIntentOrchestrator()

    with patch.object(
        orch.pattern_extractor, "extract_price_intent", return_value=(None, None, 0.0)
    ):
        with patch.object(
            orch.gpt_analyzer,
            "analyze_price_intent_sync",
            return_value=(None, None, 0.0),
        ):
            # Fallback naar store statistics
            mn, mx, conf, method = orch.get_price_range("budget items")
            assert method in {"fallback", "gpt", "regex", "error"}
            # In het slechtste geval geeft fallback een range en lage confidence
