"""
Unit tests voor VectorSearchUtils: embed-parsing en filter toepassing zonder pgvector.
"""

from unittest.mock import MagicMock

import pytest

from ai_shopify_search.core.vector_search_utils import VectorSearchUtils


def test_parse_embedding_from_json_string():
    vsu = VectorSearchUtils()
    arr = vsu._parse_embedding("[1.0, 2.5, 3]")
    assert arr == [1.0, 2.5, 3.0]


def test_parse_embedding_from_list():
    vsu = VectorSearchUtils()
    arr = vsu._parse_embedding([0.1, 0.2, 0.3])
    assert arr == [0.1, 0.2, 0.3]


def test_build_search_query_without_db_raises():
    vsu = VectorSearchUtils()
    with pytest.raises(ValueError):
        vsu.build_search_query(None, [0.0] * 1536)


def test_build_search_query_no_pgvector_returns_empty():
    # Simuleer een Session-achtige mock met .query
    mock_session = MagicMock()
    mock_query = MagicMock()
    mock_session.query.return_value = mock_query
    # Laat de branch zonder pgvector lopen door embedding-lengte niet 1536 te geven
    vsu = VectorSearchUtils()
    results, total = vsu.build_search_query(
        mock_session, [0.0, 0.1, 0.2], min_price=10, max_price=100
    )
    assert results == [] and total == 0
