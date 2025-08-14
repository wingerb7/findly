#!/usr/bin/env python3
"""
Query Analyzer Module

This module provides query analysis and intent detection functionality.
Extracted from enhanced_benchmark_search.py for better modularity.
"""

import logging
import re
from dataclasses import dataclass
from typing import Any, Dict, List, Optional

logger = logging.getLogger(__name__)

# Constants
DEFAULT_COMPLEXITY_THRESHOLD_EASY = 0.3
DEFAULT_COMPLEXITY_THRESHOLD_MEDIUM = 0.7
DEFAULT_INTENT_CONFIDENCE_THRESHOLD = 0.5


@dataclass
class QueryAnalysis:
    """Analysis of a single query."""

    query: str
    detected_intents: Dict[str, List[str]]
    intent_confidence: Dict[str, float]
    complexity_score: float
    expected_difficulty: str  # easy, medium, hard


class QueryAnalyzer:
    """
    Analyzes queries for intents, complexity, and patterns.

    Provides comprehensive query analysis for benchmark operations.
    """

    def __init__(self):
        """Initialize the query analyzer."""
        self._setup_query_categories()
        logger.info("Initialized QueryAnalyzer")

    def _setup_query_categories(self):
        """Setup query categorization patterns."""
        self.query_categories = {
            "price_intent": [
                "goedkoop",
                "duur",
                "betaalbaar",
                "exclusief",
                "premium",
                "luxe",
                "economisch",
                "voordelig",
                "korting",
                "uitverkoop",
                "clearance",
                "discount",
                "aanbieding",
                "speciale prijs",
                "laagste prijs",
                "beste deal",
                "goedkoopste",
                "duurste",
                "high-end",
                "top kwaliteit",
            ],
            "color_intent": [
                "zwart",
                "rood",
                "blauw",
                "wit",
                "groen",
                "geel",
                "paars",
                "oranje",
                "grijs",
                "bruin",
                "beige",
                "roze",
                "lila",
                "turquoise",
                "marine",
                "navy",
                "cognac",
                "goud",
                "zilver",
                "brons",
                "koper",
                "transparant",
            ],
            "size_intent": [
                "klein",
                "medium",
                "groot",
                "xl",
                "xxl",
                "xs",
                "s",
                "m",
                "l",
                "maat",
                "size",
                "afmeting",
                "dimensie",
                "breedte",
                "hoogte",
                "lengte",
                "diameter",
                "omtrek",
            ],
            "brand_intent": [
                "merk",
                "brand",
                "fabrikant",
                "producent",
                "ontwerper",
                "label",
            ],
            "material_intent": [
                "hout",
                "metaal",
                "plastic",
                "glas",
                "keramiek",
                "textiel",
                "leer",
                "katoen",
                "polyester",
                "wol",
                "zijde",
                "linnen",
                "staal",
                "aluminium",
                "koper",
                "brons",
                "marmer",
                "graniet",
            ],
            "style_intent": [
                "modern",
                "klassiek",
                "vintage",
                "retro",
                "minimalistisch",
                "eclectisch",
                "bohemian",
                "scandinavisch",
                "mediterraans",
                "industriëel",
                "landelijk",
                "urban",
                "natuurlijk",
                "elegant",
            ],
        }

    def analyze_query(self, query: str) -> QueryAnalysis:
        """
        Analyze a query for intents, complexity, and patterns.

        Args:
            query: Search query to analyze

        Returns:
            QueryAnalysis object with analysis results
        """
        query_lower = query.lower()

        # Detect intents
        detected_intents = self._detect_intents(query_lower)

        # Calculate intent confidence
        intent_confidence = self._calculate_intent_confidence(detected_intents)

        # Calculate complexity
        complexity_score = self._calculate_complexity(query, detected_intents)

        # Determine difficulty
        expected_difficulty = self._determine_difficulty(complexity_score)

        logger.debug(
            f"Analyzed query '{query}': {len(detected_intents)} intents, "
            f"complexity {complexity_score:.2f}, difficulty {expected_difficulty}"
        )

        return QueryAnalysis(
            query=query,
            detected_intents=detected_intents,
            intent_confidence=intent_confidence,
            complexity_score=complexity_score,
            expected_difficulty=expected_difficulty,
        )

    def _detect_intents(self, query_lower: str) -> Dict[str, List[str]]:
        """
        Detect intents in the query.

        Args:
            query_lower: Lowercase query string

        Returns:
            Dictionary of detected intents and their matches
        """
        detected_intents = {}

        for intent_type, patterns in self.query_categories.items():
            matches = []
            for pattern in patterns:
                if pattern in query_lower:
                    matches.append(pattern)

            if matches:
                detected_intents[intent_type] = matches

        return detected_intents

    def _calculate_intent_confidence(
        self, detected_intents: Dict[str, List[str]]
    ) -> Dict[str, float]:
        """
        Calculate confidence scores for detected intents.

        Args:
            detected_intents: Dictionary of detected intents

        Returns:
            Dictionary of intent confidence scores
        """
        intent_confidence = {}

        for intent_type, matches in detected_intents.items():
            # Calculate confidence based on number of matches and pattern specificity
            base_confidence = min(len(matches) * 0.3, 1.0)

            # Boost confidence for specific patterns
            specific_patterns = ["premium", "luxe", "exclusief", "goedkoop", "duur"]
            if any(pattern in matches for pattern in specific_patterns):
                base_confidence = min(base_confidence + 0.2, 1.0)

            intent_confidence[intent_type] = round(base_confidence, 2)

        return intent_confidence

    def _calculate_complexity(self, query: str, intents: Dict[str, List[str]]) -> float:
        """
        Calculate query complexity score.

        Args:
            query: Original query string
            intents: Detected intents

        Returns:
            Complexity score between 0.0 and 1.0
        """
        # Base complexity from query length
        length_complexity = min(len(query.split()) / 10.0, 1.0)

        # Pattern complexity
        pattern_complexity = self._calculate_pattern_complexity(query)

        # Intent complexity
        intent_complexity = min(len(intents) * 0.2, 1.0)

        # Combine complexity factors
        total_complexity = (
            length_complexity * 0.3 + pattern_complexity * 0.4 + intent_complexity * 0.3
        )

        return round(total_complexity, 2)

    def _calculate_pattern_complexity(self, query: str) -> float:
        """
        Calculate complexity based on query patterns.

        Args:
            query: Query string

        Returns:
            Pattern complexity score
        """
        complexity_score = 0.0

        # Check for special characters
        special_chars = len(re.findall(r"[^\w\s]", query))
        complexity_score += min(special_chars * 0.1, 0.3)

        # Check for numbers
        numbers = len(re.findall(r"\d+", query))
        complexity_score += min(numbers * 0.1, 0.2)

        # Check for compound words
        compound_words = len(re.findall(r"\w+-\w+", query))
        complexity_score += min(compound_words * 0.15, 0.2)

        # Check for quotes or parentheses
        if '"' in query or "'" in query or "(" in query or ")" in query:
            complexity_score += 0.1

        return min(complexity_score, 1.0)

    def _determine_difficulty(self, complexity_score: float) -> str:
        """
        Determine query difficulty based on complexity score.

        Args:
            complexity_score: Calculated complexity score

        Returns:
            Difficulty level: easy, medium, or hard
        """
        if complexity_score < DEFAULT_COMPLEXITY_THRESHOLD_EASY:
            return "easy"
        elif complexity_score < DEFAULT_COMPLEXITY_THRESHOLD_MEDIUM:
            return "medium"
        else:
            return "hard"

    def get_primary_intent(self, detected_intents: Dict[str, List[str]]) -> str:
        """
        Get the primary intent from detected intents.

        Args:
            detected_intents: Dictionary of detected intents

        Returns:
            Primary intent type or "general"
        """
        if not detected_intents:
            return "general"

        # Prioritize certain intents
        priority_intents = ["price_intent", "brand_intent", "color_intent"]

        for intent in priority_intents:
            if intent in detected_intents:
                return intent

        # Return first intent if no priority intents found
        return list(detected_intents.keys())[0]

    def get_secondary_intents(
        self, detected_intents: Dict[str, List[str]], primary_intent: str
    ) -> List[str]:
        """
        Get secondary intents (all except primary).

        Args:
            detected_intents: Dictionary of detected intents
            primary_intent: Primary intent type

        Returns:
            List of secondary intent types
        """
        secondary_intents = []

        for intent_type in detected_intents.keys():
            if intent_type != primary_intent:
                secondary_intents.append(intent_type)

        return secondary_intents

    def get_intent_summary(self, query_analysis: QueryAnalysis) -> Dict[str, Any]:
        """
        Get a summary of query analysis.

        Args:
            query_analysis: QueryAnalysis object

        Returns:
            Summary dictionary
        """
        primary_intent = self.get_primary_intent(query_analysis.detected_intents)
        secondary_intents = self.get_secondary_intents(
            query_analysis.detected_intents, primary_intent
        )

        return {
            "query": query_analysis.query,
            "primary_intent": primary_intent,
            "secondary_intents": secondary_intents,
            "complexity_score": query_analysis.complexity_score,
            "difficulty": query_analysis.expected_difficulty,
            "intent_confidence": query_analysis.intent_confidence,
            "total_intents": len(query_analysis.detected_intents),
        }
