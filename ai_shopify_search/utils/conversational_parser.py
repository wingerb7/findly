#!/usr/bin/env python3
"""
Conversational Query Parser

Parses natural language queries into structured filters and embedding search terms.
Supports Dutch and English queries for rich product attributes.
"""

import logging
import re
from typing import Dict, List, Optional, Tuple

logger = logging.getLogger(__name__)


class ConversationalQueryParser:
    """Parser for natural language product queries."""

    def __init__(self):
        # Dutch color mappings
        self.color_mappings = {
            # Basic colors
            "blauw": "Blauw",
            "blue": "Blauw",
            "rood": "Rood",
            "red": "Rood",
            "groen": "Groen",
            "green": "Groen",
            "geel": "Geel",
            "yellow": "Geel",
            "zwart": "Zwart",
            "black": "Zwart",
            "wit": "Wit",
            "white": "Wit",
            "grijs": "Grijs",
            "gray": "Grijs",
            "grey": "Grijs",
            "oranje": "Oranje",
            "orange": "Oranje",
            "paars": "Paars",
            "purple": "Paars",
            "roze": "Roze",
            "pink": "Roze",
            "bruin": "Bruin",
            "brown": "Bruin",
            "beige": "Beige",
            "navy": "Navy",
            "marine": "Navy",
            "burgundy": "Bordeaux",
            "bordeaux": "Bordeaux",
            "mint": "Mint",
            "mintgroen": "Mint",
            "coral": "Coral",
            "koraal": "Coral",
            "turquoise": "Turquoise",
            "turkoois": "Turquoise",
            "gold": "Goud",
            "goud": "Goud",
            "silver": "Zilver",
            "zilver": "Zilver",
        }

        # Material mappings
        self.material_mappings = {
            "katoen": "Katoen",
            "cotton": "Katoen",
            "polyester": "Polyester",
            "leer": "Leer",
            "leather": "Leer",
            "suede": "Suede",
            "suede": "Suede",
            "denim": "Denim",
            "spijkerstof": "Denim",
            "wol": "Wol",
            "wool": "Wol",
            "zijde": "Zijde",
            "silk": "Zijde",
            "linnen": "Linnen",
            "linen": "Linnen",
            "elastaan": "Elastaan",
            "spandex": "Elastaan",
            "nylon": "Nylon",
            "acryl": "Acryl",
            "acrylic": "Acryl",
            "cashmere": "Cashmere",
            "kasjmier": "Cashmere",
            "mesh": "Mesh",
            "gore-tex": "Gore-Tex",
            "goretex": "Gore-Tex",
            "neopreen": "Neopreen",
            "canvas": "Canvas",
            "synthetisch": "Synthetisch",
            "synthetic": "Synthetisch",
            "ademend": "Ademend materiaal",
            "breathable": "Ademend materiaal",
            "sneldrogend": "Sneldrogend",
            "quick-dry": "Sneldrogend",
        }

        # Size mappings
        self.size_mappings = {
            "xs": "XS",
            "extra small": "XS",
            "extra klein": "XS",
            "s": "S",
            "small": "S",
            "klein": "S",
            "m": "M",
            "medium": "M",
            "middel": "M",
            "l": "L",
            "large": "L",
            "groot": "L",
            "xl": "XL",
            "extra large": "XL",
            "extra groot": "XL",
            "xxl": "XXL",
            "2xl": "XXL",
            "extra extra large": "XXL",
            "xxxl": "XXXL",
            "3xl": "XXXL",
        }

        # Gender mappings
        self.gender_mappings = {
            "heren": "Heren",
            "men": "Heren",
            "man": "Heren",
            "mannelijk": "Heren",
            "dames": "Dames",
            "women": "Dames",
            "vrouw": "Dames",
            "vrouwelijk": "Dames",
            "unisex": "Unisex",
            "uniseks": "Unisex",
            "gender neutraal": "Unisex",
        }

        # Season mappings
        self.season_mappings = {
            "lente": "Lente",
            "spring": "Lente",
            "zomer": "Zomer",
            "summer": "Zomer",
            "herfst": "Herfst",
            "autumn": "Herfst",
            "fall": "Herfst",
            "winter": "Winter",
        }

        # Age group mappings
        self.age_group_mappings = {
            "kinderen": "Kinderen",
            "kids": "Kinderen",
            "junior": "Kinderen",
            "volwassen": "Volwassene",
            "adult": "Volwassene",
            "baby": "Baby",
            "toddler": "Baby",
        }

        # Occasion mappings
        self.occasion_mappings = {
            "sport": "Sport",
            "sporten": "Sport",
            "training": "Sport",
            "casual": "Casual",
            "dagelijks": "Casual",
            "everyday": "Casual",
            "feest": "Feest",
            "party": "Feest",
            "avond": "Feest",
            "werk": "Werk",
            "business": "Werk",
            "kantoor": "Werk",
            "outdoor": "Outdoor",
            "buiten": "Outdoor",
            "hiking": "Outdoor",
            "formal": "Formeel",
            "formeel": "Formeel",
            "elegant": "Formeel",
        }

        # Product type mappings
        self.product_type_mappings = {
            "schoenen": "Schoenen",
            "shoes": "Schoenen",
            "sneakers": "Schoenen",
            "jurk": "Jurk",
            "dress": "Jurk",
            "broek": "Broek",
            "pants": "Broek",
            "jeans": "Broek",
            "shirt": "Shirt",
            "top": "Shirt",
            "blouse": "Shirt",
            "jacket": "Jacket",
            "jas": "Jacket",
            "vest": "Jacket",
            "hoodie": "Hoodie",
            "sweater": "Hoodie",
            "trui": "Hoodie",
            "legging": "Legging",
            "leggings": "Legging",
            "short": "Short",
            "shorts": "Short",
            "korte broek": "Short",
            "sport bh": "Sport BH",
            "sports bra": "Sport BH",
            "yoga mat": "Yoga Mat",
            "yogamat": "Yoga Mat",
        }

    def parse_query(self, query: str) -> Tuple[Dict, List[str]]:
        """
        Parse natural language query into filters and embedding search terms.

        Args:
            query: Natural language query (e.g., "blauwe katoenen unisex zomerjurk maat M")

        Returns:
            Tuple of (filters_dict, embedding_search_terms)
        """
        query_lower = query.lower().strip()

        filters = {}
        embedding_terms = []

        # Extract colors
        colors = self._extract_colors(query_lower)
        if colors:
            filters["colors"] = colors
            embedding_terms.extend(colors)

        # Extract materials
        materials = self._extract_materials(query_lower)
        if materials:
            filters["materials"] = materials
            embedding_terms.extend(materials)

        # Extract sizes
        sizes = self._extract_sizes(query_lower)
        if sizes:
            filters["sizes"] = sizes
            embedding_terms.extend(sizes)

        # Extract gender
        gender = self._extract_gender(query_lower)
        if gender:
            filters["gender"] = gender
            embedding_terms.extend(gender)

        # Extract season
        season = self._extract_season(query_lower)
        if season:
            filters["season"] = season
            embedding_terms.extend(season)

        # Extract age group
        age_group = self._extract_age_group(query_lower)
        if age_group:
            filters["age_group"] = age_group
            embedding_terms.extend(age_group)

        # Extract occasion
        occasion = self._extract_occasion(query_lower)
        if occasion:
            filters["occasion"] = occasion
            embedding_terms.extend(occasion)

        # Extract product type
        product_type = self._extract_product_type(query_lower)
        if product_type:
            filters["product_type"] = product_type
            embedding_terms.extend(product_type)

        # Extract additional keywords for embedding search
        additional_terms = self._extract_additional_terms(query_lower, filters)
        embedding_terms.extend(additional_terms)

        logger.info(f"Parsed query '{query}' into filters: {filters}")
        logger.info(f"Embedding search terms: {embedding_terms}")

        return filters, embedding_terms

    def _extract_colors(self, query: str) -> List[str]:
        """Extract colors from query."""
        colors = []
        for color_key, color_value in self.color_mappings.items():
            if color_key in query:
                colors.append(color_value)
        return list(set(colors))  # Remove duplicates

    def _extract_materials(self, query: str) -> List[str]:
        """Extract materials from query."""
        materials = []
        for material_key, material_value in self.material_mappings.items():
            if material_key in query:
                materials.append(material_value)
        return list(set(materials))

    def _extract_sizes(self, query: str) -> List[str]:
        """Extract sizes from query."""
        sizes = []

        # Check for explicit size mentions
        for size_key, size_value in self.size_mappings.items():
            if size_key in query:
                sizes.append(size_value)

        # Check for size patterns like "maat M", "size L", etc.
        size_patterns = [
            r"maat\s+([smlx]+)",  # maat M, maat L, etc.
            r"size\s+([smlx]+)",  # size M, size L, etc.
            r"(\d{2,3})\s*cm",  # 42 cm, 43cm, etc.
        ]

        for pattern in size_patterns:
            matches = re.findall(pattern, query)
            for match in matches:
                if match.upper() in self.size_mappings:
                    sizes.append(self.size_mappings[match.upper()])
                elif match.isdigit() and 35 <= int(match) <= 50:  # Shoe sizes
                    sizes.append(match)

        return list(set(sizes))

    def _extract_gender(self, query: str) -> List[str]:
        """Extract gender from query."""
        gender = []
        for gender_key, gender_value in self.gender_mappings.items():
            if gender_key in query:
                gender.append(gender_value)
        return list(set(gender))

    def _extract_season(self, query: str) -> List[str]:
        """Extract season from query."""
        season = []
        for season_key, season_value in self.season_mappings.items():
            if season_key in query:
                season.append(season_value)
        return list(set(season))

    def _extract_age_group(self, query: str) -> List[str]:
        """Extract age group from query."""
        age_group = []
        for age_key, age_value in self.age_group_mappings.items():
            if age_key in query:
                age_group.append(age_value)
        return list(set(age_group))

    def _extract_occasion(self, query: str) -> List[str]:
        """Extract occasion from query."""
        occasion = []
        for occasion_key, occasion_value in self.occasion_mappings.items():
            if occasion_key in query:
                occasion.append(occasion_value)
        return list(set(occasion))

    def _extract_product_type(self, query: str) -> List[str]:
        """Extract product type from query."""
        product_type = []
        for type_key, type_value in self.product_type_mappings.items():
            if type_key in query:
                product_type.append(type_value)
        return list(set(product_type))

    def _extract_additional_terms(self, query: str, filters: Dict) -> List[str]:
        """Extract additional terms for embedding search."""
        additional_terms = []

        # Add size terms if not already captured
        if "sizes" not in filters:
            size_terms = ["klein", "groot", "medium", "maat"]
            for term in size_terms:
                if term in query:
                    additional_terms.append(term)

        # Add style terms
        style_terms = [
            "comfortabel",
            "stijlvol",
            "sportief",
            "elegant",
            "casual",
            "modern",
        ]
        for term in style_terms:
            if term in query:
                additional_terms.append(term)

        # Add brand terms if mentioned
        brand_pattern = r"\b(nike|adidas|puma|reebok|under\s+armour|new\s+balance|asics|brooks|hoka|on\s+running|mizuno|salomon)\b"
        brands = re.findall(brand_pattern, query)
        additional_terms.extend(brands)

        return list(set(additional_terms))


# Global parser instance
conversational_parser = ConversationalQueryParser()


def parse_conversational_query(query: str) -> Tuple[Dict, List[str]]:
    """
    Parse conversational query into filters and embedding search terms.

    Args:
        query: Natural language query

    Returns:
        Tuple of (filters_dict, embedding_search_terms)
    """
    return conversational_parser.parse_query(query)
