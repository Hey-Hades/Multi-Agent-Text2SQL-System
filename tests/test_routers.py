"""
Tests for all router functions in the multi-agent graph.

Routers are pure functions that determine conditional routing
based on state — they don't modify state, just return a string.
These tests verify every routing path is correct.
"""
import pytest
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from agents.agents import (
    router_node,
    validation_router,
    evaluator_router,
    feedback_router,
)
from agents.schemas import EvalEnum


# ==================== RELEVANCE ROUTER ====================

class TestRouterNode:
    """Tests for the relevance-based router (after relevance_checker)."""

    def test_routes_to_generator_on_pass(self):
        state = {"relevance_evaluation": EvalEnum.PASS}
        result = router_node(state, {})
        assert result == "sql_generator"

    def test_routes_to_finalize_on_fail(self):
        state = {"relevance_evaluation": EvalEnum.FAIL}
        result = router_node(state, {})
        assert result == "finalize_answer"


# ==================== VALIDATION ROUTER ====================

class TestValidationRouter:
    """Tests for the SQL validation router (after sql_validator)."""

    def test_routes_to_evaluator_when_valid(self):
        state = {"sql_validation_result": True}
        result = validation_router(state, {})
        assert result == "query_evaluator"

    def test_routes_to_feedback_when_invalid(self):
        state = {"sql_validation_result": False}
        result = validation_router(state, {})
        assert result == "feedback_formatter"

    def test_routes_to_feedback_when_none(self):
        """If validation result is None (missing), should route to feedback."""
        state = {"sql_validation_result": None}
        result = validation_router(state, {})
        assert result == "feedback_formatter"


# ==================== EVALUATOR ROUTER ====================

class TestEvaluatorRouter:
    """Tests for the semantic evaluation router (after query_evaluator)."""

    def test_routes_to_executor_on_pass(self):
        state = {"evaluator_result": EvalEnum.PASS}
        result = evaluator_router(state, {})
        assert result == "sql_executor"

    def test_routes_to_feedback_on_fail(self):
        state = {"evaluator_result": EvalEnum.FAIL}
        result = evaluator_router(state, {})
        assert result == "feedback_formatter"


# ==================== FEEDBACK ROUTER ====================

class TestFeedbackRouter:
    """Tests for the feedback loop router (after feedback_formatter)."""

    def test_retries_when_under_limit(self):
        state = {"current_loop_count": 1, "max_feedback_loops": 3}
        result = feedback_router(state, {})
        assert result == "sql_generator"

    def test_retries_when_well_under_limit(self):
        state = {"current_loop_count": 0, "max_feedback_loops": 3}
        result = feedback_router(state, {})
        assert result == "sql_generator"

    def test_finalizes_when_at_limit(self):
        state = {"current_loop_count": 3, "max_feedback_loops": 3}
        result = feedback_router(state, {})
        assert result == "finalize_answer"

    def test_finalizes_when_over_limit(self):
        state = {"current_loop_count": 5, "max_feedback_loops": 3}
        result = feedback_router(state, {})
        assert result == "finalize_answer"

    def test_zero_max_loops_means_no_retries(self):
        """Setting max_feedback_loops=0 should finalize after first failure."""
        state = {"current_loop_count": 1, "max_feedback_loops": 0}
        result = feedback_router(state, {})
        assert result == "finalize_answer"

    def test_defaults_when_missing_values(self):
        """When state values are missing, defaults should apply."""
        state = {}  # No values set
        result = feedback_router(state, {})
        # current_loop_count defaults to 0, max_feedback_loops defaults to 3
        # 0 < 3, so should retry
        assert result == "sql_generator"

    def test_last_retry_attempt(self):
        """At count=2 with max=3, should still retry (one more attempt)."""
        state = {"current_loop_count": 2, "max_feedback_loops": 3}
        result = feedback_router(state, {})
        assert result == "sql_generator"

    def test_exact_boundary(self):
        """At count=3 with max=3, should finalize (3 >= 3)."""
        state = {"current_loop_count": 3, "max_feedback_loops": 3}
        result = feedback_router(state, {})
        assert result == "finalize_answer"
