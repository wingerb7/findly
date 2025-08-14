#!/usr/bin/env python3
"""
Agent Interfaces - AI-driven filtering and refinement.
Handles conversational refinements and adaptive filtering interfaces.
"""

import logging
from typing import Any, Dict, List, Optional

from ai_shopify_search.api.schemas import ConversationalRefinements
from ai_shopify_search.features.adaptive_filters import AdaptiveFilterOrchestrator
from ai_shopify_search.features.refinement_agent import ConversationalRefinementAgent

logger = logging.getLogger(__name__)


class AgentInterfaces:
    """Handles AI-driven filtering and refinement interfaces."""

    def __init__(self):
        self.logger = logger
        self._initialize_agents()

    def _initialize_agents(self):
        """Initialize AI agents with error handling."""
        try:
            self.refinement_agent = ConversationalRefinementAgent()
            logger.info("✅ [AGENT] ConversationalRefinementAgent initialized")
        except Exception as e:
            logger.warning(
                f"⚠️ [AGENT] Failed to initialize ConversationalRefinementAgent: {e}"
            )
            self.refinement_agent = None

        try:
            self.adaptive_filters = AdaptiveFilterOrchestrator()
            logger.info("✅ [AGENT] AdaptiveFilterOrchestrator initialized")
        except Exception as e:
            logger.warning(
                f"⚠️ [AGENT] Failed to initialize AdaptiveFilterOrchestrator: {e}"
            )
            self.adaptive_filters = None

    async def apply_conversational_refinements(
        self,
        query: str,
        results: List[Dict[str, Any]],
        refinements: ConversationalRefinements,
    ) -> List[Dict[str, Any]]:
        """Apply conversational refinements to search results."""
        if not self.refinement_agent:
            logger.warning("⚠️ [REFINEMENT] ConversationalRefinementAgent not available")
            return results

        try:
            logger.info(
                f"🔍 [REFINEMENT] Applying conversational refinements to {len(results)} results"
            )
            refined_results = await self.refinement_agent.apply_refinements(
                query=query, results=results, refinements=refinements
            )
            logger.info(
                f"✅ [REFINEMENT] Applied refinements, returned {len(refined_results)} results"
            )
            return refined_results
        except Exception as e:
            logger.error(
                f"❌ [REFINEMENT] Failed to apply conversational refinements: {e}"
            )
            return results

    async def apply_adaptive_filters(
        self,
        results: List[Dict[str, Any]],
        query: str,
        user_context: Optional[Dict[str, Any]] = None,
    ) -> List[Dict[str, Any]]:
        """Apply adaptive filters to search results."""
        if not self.adaptive_filters:
            logger.warning("⚠️ [ADAPTIVE] AdaptiveFilterOrchestrator not available")
            return results

        try:
            logger.info(
                f"🔍 [ADAPTIVE] Applying adaptive filters to {len(results)} results"
            )
            filtered_results = await self.adaptive_filters.apply_filters(
                results=results, query=query, user_context=user_context
            )
            logger.info(
                f"✅ [ADAPTIVE] Applied filters, returned {len(filtered_results)} results"
            )
            return filtered_results
        except Exception as e:
            logger.error(f"❌ [ADAPTIVE] Failed to apply adaptive filters: {e}")
            return results

    async def get_search_suggestions(
        self, query: str, user_context: Optional[Dict[str, Any]] = None
    ) -> List[str]:
        """Get AI-generated search suggestions based on the query."""
        if not self.refinement_agent:
            logger.warning(
                "⚠️ [SUGGESTIONS] ConversationalRefinementAgent not available"
            )
            return []

        try:
            logger.info(f"💡 [SUGGESTIONS] Generating suggestions for query: '{query}'")
            suggestions = await self.refinement_agent.generate_suggestions(
                query=query, user_context=user_context
            )
            logger.info(f"✅ [SUGGESTIONS] Generated {len(suggestions)} suggestions")
            return suggestions
        except Exception as e:
            logger.error(f"❌ [SUGGESTIONS] Failed to generate suggestions: {e}")
            return []

    async def analyze_search_intent(
        self, query: str, user_context: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """Analyze search intent using AI agents."""
        if not self.refinement_agent:
            logger.warning("⚠️ [INTENT] ConversationalRefinementAgent not available")
            return {"intent": "unknown", "confidence": 0.0}

        try:
            logger.info(f"🧠 [INTENT] Analyzing intent for query: '{query}'")
            intent_analysis = await self.refinement_agent.analyze_intent(
                query=query, user_context=user_context
            )
            logger.info(
                f"✅ [INTENT] Analyzed intent: {intent_analysis.get('intent', 'unknown')}"
            )
            return intent_analysis
        except Exception as e:
            logger.error(f"❌ [INTENT] Failed to analyze intent: {e}")
            return {"intent": "unknown", "confidence": 0.0}

    async def apply_smart_ranking(
        self,
        results: List[Dict[str, Any]],
        query: str,
        user_context: Optional[Dict[str, Any]] = None,
    ) -> List[Dict[str, Any]]:
        """Apply smart ranking to search results using AI."""
        if not self.adaptive_filters:
            logger.warning("⚠️ [RANKING] AdaptiveFilterOrchestrator not available")
            return results

        try:
            logger.info(
                f"📊 [RANKING] Applying smart ranking to {len(results)} results"
            )
            ranked_results = await self.adaptive_filters.apply_smart_ranking(
                results=results, query=query, user_context=user_context
            )
            logger.info(
                f"✅ [RANKING] Applied smart ranking, returned {len(ranked_results)} results"
            )
            return ranked_results
        except Exception as e:
            logger.error(f"❌ [RANKING] Failed to apply smart ranking: {e}")
            return results

    async def generate_search_explanations(
        self, query: str, results: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """Generate explanations for search results using AI."""
        if not self.refinement_agent:
            logger.warning(
                "⚠️ [EXPLANATIONS] ConversationalRefinementAgent not available"
            )
            return {"explanation": "AI explanations not available"}

        try:
            logger.info(
                f"📝 [EXPLANATIONS] Generating explanations for query: '{query}'"
            )
            explanations = await self.refinement_agent.generate_explanations(
                query=query, results=results
            )
            logger.info(f"✅ [EXPLANATIONS] Generated explanations")
            return explanations
        except Exception as e:
            logger.error(f"❌ [EXPLANATIONS] Failed to generate explanations: {e}")
            return {"explanation": "Failed to generate explanations"}

    def get_agent_status(self) -> Dict[str, bool]:
        """Get the status of all AI agents."""
        return {
            "refinement_agent": self.refinement_agent is not None,
            "adaptive_filters": self.adaptive_filters is not None,
        }

    async def health_check(self) -> Dict[str, Any]:
        """Perform health check on all AI agents."""
        health_status = {"overall": True, "agents": {}, "errors": []}

        # Check refinement agent
        if self.refinement_agent:
            try:
                # Simple health check - try to analyze a basic query
                intent = await self.refinement_agent.analyze_intent("test")
                health_status["agents"]["refinement_agent"] = True
            except Exception as e:
                health_status["agents"]["refinement_agent"] = False
                health_status["errors"].append(f"Refinement agent error: {e}")
                health_status["overall"] = False
        else:
            health_status["agents"]["refinement_agent"] = False
            health_status["errors"].append("Refinement agent not initialized")
            health_status["overall"] = False

        # Check adaptive filters
        if self.adaptive_filters:
            try:
                # Simple health check - try to apply basic filters
                test_results = [{"id": 1, "title": "test"}]
                filtered = await self.adaptive_filters.apply_filters(
                    test_results, "test"
                )
                health_status["agents"]["adaptive_filters"] = True
            except Exception as e:
                health_status["agents"]["adaptive_filters"] = False
                health_status["errors"].append(f"Adaptive filters error: {e}")
                health_status["overall"] = False
        else:
            health_status["agents"]["adaptive_filters"] = False
            health_status["errors"].append("Adaptive filters not initialized")
            health_status["overall"] = False

        return health_status
