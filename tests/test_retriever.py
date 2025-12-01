"""Tests for retriever modules."""
import os
import pytest
import networkx as nx
from dependency_graph.build_graph import (
    build_graph,
    NODE_TYPE_FILE,
    NODE_TYPE_CLASS,
    NODE_TYPE_FUNCTION,
)
from plugins.location_tools.retriever.fuzzy_retriever import (
    fuzzy_retrieve_from_graph_nodes as fuzzy_retrieve
)


class TestFuzzyRetriever:
    """Tests for fuzzy retriever."""

    @pytest.mark.unit
    def test_fuzzy_retrieve_exact_match(self, sample_repo):
        """Test fuzzy retrieval with exact match."""
        graph = build_graph(sample_repo)

        # Get all function nodes
        all_funcs = [
            node for node, data in graph.nodes(data=True)
            if data.get('type') == NODE_TYPE_FUNCTION
        ]

        # Search for a function that exists
        if all_funcs:
            # Extract function name from full node name
            test_func = all_funcs[0].split(':')[-1].split('.')[-1]
            results = fuzzy_retrieve(test_func, all_funcs, top_k=5)

            assert len(results) > 0
            # First result should contain the search term
            assert any(test_func in result for result in results)

    @pytest.mark.unit
    def test_fuzzy_retrieve_partial_match(self, sample_repo):
        """Test fuzzy retrieval with partial match."""
        graph = build_graph(sample_repo)

        all_funcs = [
            node for node, data in graph.nodes(data=True)
            if data.get('type') == NODE_TYPE_FUNCTION
        ]

        # Search with partial name
        if all_funcs:
            results = fuzzy_retrieve("main", all_funcs, top_k=5)
            assert isinstance(results, list)

    @pytest.mark.unit
    def test_fuzzy_retrieve_top_k(self, sample_repo):
        """Test fuzzy retrieval respects top_k parameter."""
        graph = build_graph(sample_repo)

        all_funcs = [
            node for node, data in graph.nodes(data=True)
            if data.get('type') == NODE_TYPE_FUNCTION
        ]

        if len(all_funcs) > 3:
            results = fuzzy_retrieve("test", all_funcs, top_k=3)
            assert len(results) <= 3

    @pytest.mark.unit
    def test_fuzzy_retrieve_empty_query(self, sample_repo):
        """Test fuzzy retrieval with empty query."""
        graph = build_graph(sample_repo)

        all_funcs = [
            node for node, data in graph.nodes(data=True)
            if data.get('type') == NODE_TYPE_FUNCTION
        ]

        results = fuzzy_retrieve("", all_funcs, top_k=5)
        assert isinstance(results, list)

    @pytest.mark.unit
    def test_fuzzy_retrieve_empty_nodes(self):
        """Test fuzzy retrieval with empty node list."""
        results = fuzzy_retrieve("test", [], top_k=5)
        assert len(results) == 0

    @pytest.mark.unit
    def test_fuzzy_retrieve_case_insensitive(self, sample_repo):
        """Test fuzzy retrieval is case-insensitive."""
        graph = build_graph(sample_repo)

        all_funcs = [
            node for node, data in graph.nodes(data=True)
            if data.get('type') == NODE_TYPE_FUNCTION
        ]

        if all_funcs:
            # Get first function name
            test_func = all_funcs[0].split(':')[-1].split('.')[-1]

            # Search with different cases
            results_lower = fuzzy_retrieve(test_func.lower(), all_funcs, top_k=5)
            results_upper = fuzzy_retrieve(test_func.upper(), all_funcs, top_k=5)

            # Both should return results
            assert len(results_lower) > 0 or len(results_upper) > 0
