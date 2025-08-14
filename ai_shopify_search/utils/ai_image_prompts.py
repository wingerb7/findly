#!/usr/bin/env python3
"""
AI Image Prompt Generator

Generates DALL·E 3 prompts for product images based on product categories and attributes.
Supports multiple product types with category-specific prompt templates.
"""

import logging
import re
from typing import Any, Dict, List, Optional

logger = logging.getLogger(__name__)


class AIImagePromptGenerator:
    """Generator for AI image prompts based on product categories."""

    def __init__(self):
        # Category detection keywords
        self.category_keywords = {
            "meubels_interieur": [
                "tafel",
                "stoel",
                "bank",
                "kast",
                "meubel",
                "interieur",
                "woonkamer",
                "slaapkamer",
                "keuken",
                "badkamer",
                "bureau",
                "boekenkast",
                "tv-meubel",
                "eetkamer",
                "salontafel",
                "table",
                "chair",
                "sofa",
                "cabinet",
                "furniture",
                "interior",
                "living room",
                "bedroom",
                "kitchen",
                "bathroom",
                "desk",
                "bookshelf",
                "tv stand",
                "dining room",
                "coffee table",
            ],
            "mode_kleding": [
                "shirt",
                "broek",
                "jurk",
                "jas",
                "schoen",
                "trui",
                "hoodie",
                "legging",
                "short",
                "blouse",
                "vest",
                "sweater",
                "pants",
                "dress",
                "jacket",
                "shoe",
                "boot",
                "sneaker",
                "kleding",
                "kledingstuk",
                "outfit",
                "kostuum",
                "pak",
                "rok",
                "blazer",
            ],
            "sieraden_accessoires": [
                "ring",
                "ketting",
                "armband",
                "oorbel",
                "horloge",
                "tas",
                "riem",
                "sjaal",
                "hoed",
                "ring",
                "necklace",
                "bracelet",
                "earring",
                "watch",
                "bag",
                "belt",
                "scarf",
                "hat",
                "sieraad",
                "accessoire",
                "juwelen",
                "juweel",
                "horloge",
                "handtas",
                "rugzak",
            ],
            "sport_sportartikelen": [
                "sport",
                "fitness",
                "hardlopen",
                "voetbal",
                "tennis",
                "basketbal",
                "yoga",
                "zwemmen",
                "sport",
                "fitness",
                "running",
                "football",
                "tennis",
                "basketball",
                "yoga",
                "swimming",
                "sportartikel",
                "sportuitrusting",
                "trainingsmateriaal",
                "sportkleding",
                "sportschoen",
            ],
        }

        # Prompt templates per category
        self.prompt_templates = {
            "meubels_interieur": {
                "template": "Realistische productfoto van {title}, {materials}, {colors}, {dimensions}, modern interieurontwerp, op een witte achtergrond, hoge resolutie, professioneel belicht, studio fotografie",
                "style": "realistic, professional, interior design, white background, high resolution",
            },
            "mode_kleding": {
                "template": "Flatlay productfoto van {title}, {materials}, {colors}, maat {sizes}, minimalistische studio setting, witte achtergrond, professioneel belicht, fashion photography",
                "style": "flatlay, fashion, minimalist, white background, professional lighting",
            },
            "sieraden_accessoires": {
                "template": "Macro productfoto van {title}, {materials}, {colors}, hoge resolutie, close-up op witte achtergrond, luxueuze uitstraling, studio belichting",
                "style": "macro, luxury, close-up, white background, high resolution, elegant",
            },
            "sport_sportartikelen": {
                "template": "Productfoto van {title}, {materials}, {colors}, maat {sizes}, floating product shot, witte achtergrond, sportieve en moderne stijl, studio belichting",
                "style": "sporty, modern, floating, white background, dynamic, professional",
            },
            "fallback": {
                "template": "Professionele productfoto van {title}, {materials}, {colors}, witte achtergrond, studio belichting, hoge resolutie, e-commerce product shot",
                "style": "professional, product photography, white background, high resolution",
            },
        }

    def detect_category(self, product: Dict[str, Any]) -> str:
        """
        Detect product category based on title, product_type, and tags.

        Args:
            product: Product dictionary with title, product_type, tags

        Returns:
            Category string (meubels_interieur, mode_kleding, sieraden_accessoires, sport_sportartikelen, fallback)
        """
        title_lower = product.get("title", "").lower()
        product_type_lower = product.get("product_type", "").lower()
        tags = [tag.lower() for tag in product.get("tags", [])]

        # Combine all text for category detection
        all_text = f"{title_lower} {product_type_lower} {' '.join(tags)}"

        # Check each category
        for category, keywords in self.category_keywords.items():
            for keyword in keywords:
                if keyword in all_text:
                    logger.debug(
                        f"Detected category '{category}' for product '{product.get('title')}' based on keyword '{keyword}'"
                    )
                    return category

        # Fallback if no category detected
        logger.debug(
            f"No specific category detected for product '{product.get('title')}', using fallback"
        )
        return "fallback"

    def extract_attributes(self, product: Dict[str, Any]) -> Dict[str, str]:
        """
        Extract attributes from product for prompt generation.

        Args:
            product: Product dictionary with product_attributes

        Returns:
            Dictionary with extracted attributes
        """
        attributes = product.get("product_attributes", {})

        # Extract materials
        materials = attributes.get("materials", [])
        if isinstance(materials, list) and materials:
            materials_str = ", ".join(materials[:3])  # Max 3 materials
        else:
            materials_str = "hoogwaardige materialen"

        # Extract colors
        colors = attributes.get("colors", [])
        if isinstance(colors, list) and colors:
            colors_str = ", ".join(colors[:3])  # Max 3 colors
        else:
            colors_str = "moderne kleuren"

        # Extract sizes
        sizes = attributes.get("sizes", [])
        if isinstance(sizes, list) and sizes:
            sizes_str = ", ".join(sizes[:2])  # Max 2 sizes
        else:
            sizes_str = "verschillende maten"

        # Extract dimensions
        dimensions = attributes.get("dimensions", {})
        if isinstance(dimensions, dict):
            dim_parts = []
            if "height" in dimensions:
                dim_parts.append(f"hoogte {dimensions['height']}")
            if "width" in dimensions:
                dim_parts.append(f"breedte {dimensions['width']}")
            if "depth" in dimensions:
                dim_parts.append(f"diepte {dimensions['depth']}")
            dimensions_str = (
                ", ".join(dim_parts) if dim_parts else "standaard afmetingen"
            )
        else:
            dimensions_str = "standaard afmetingen"

        return {
            "materials": materials_str,
            "colors": colors_str,
            "sizes": sizes_str,
            "dimensions": dimensions_str,
        }

    def build_ai_image_prompt(self, product: Dict[str, Any]) -> Dict[str, str]:
        """
        Build AI image prompt for a product.

        Args:
            product: Product dictionary with all attributes

        Returns:
            Dictionary with 'prompt' and 'style' keys
        """
        try:
            # Detect category
            category = self.detect_category(product)

            # Extract attributes
            attrs = self.extract_attributes(product)

            # Get template
            template_data = self.prompt_templates.get(
                category, self.prompt_templates["fallback"]
            )
            template = template_data["template"]
            style = template_data["style"]

            # Build prompt
            title = product.get("title", "product")

            # Replace placeholders in template
            prompt = template.format(
                title=title,
                materials=attrs["materials"],
                colors=attrs["colors"],
                sizes=attrs["sizes"],
                dimensions=attrs["dimensions"],
            )

            # Clean up the prompt
            prompt = self._clean_prompt(prompt)

            logger.debug(
                f"Generated prompt for product '{title}' (category: {category}): {prompt}"
            )

            return {"prompt": prompt, "style": style, "category": category}

        except Exception as e:
            logger.error(
                f"Error building AI image prompt for product {product.get('title', 'unknown')}: {e}"
            )

            # Fallback prompt
            title = product.get("title", "product")
            return {
                "prompt": f"Professionele productfoto van {title}, witte achtergrond, studio belichting, hoge resolutie",
                "style": "professional, product photography, white background, high resolution",
                "category": "fallback",
            }

    def _clean_prompt(self, prompt: str) -> str:
        """
        Clean and optimize the prompt for better AI generation.

        Args:
            prompt: Raw prompt string

        Returns:
            Cleaned prompt string
        """
        # Remove extra whitespace
        prompt = re.sub(r"\s+", " ", prompt)

        # Remove duplicate words
        words = prompt.split()
        seen = set()
        unique_words = []
        for word in words:
            if word.lower() not in seen:
                unique_words.append(word)
                seen.add(word.lower())

        # Limit prompt length
        cleaned_prompt = " ".join(unique_words)
        if len(cleaned_prompt) > 1000:
            cleaned_prompt = cleaned_prompt[:1000] + "..."

        return cleaned_prompt.strip()


# Global instance
ai_prompt_generator = AIImagePromptGenerator()


def build_ai_image_prompt(product: Dict[str, Any]) -> Dict[str, str]:
    """
    Build AI image prompt for a product.

    Args:
        product: Product dictionary with all attributes

    Returns:
        Dictionary with 'prompt', 'style', and 'category' keys
    """
    return ai_prompt_generator.build_ai_image_prompt(product)
