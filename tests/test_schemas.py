"""
Tests for Pydantic schemas and enums used for structured LLM output.

Validates that the schemas enforce the correct structure and
constraints that the agents depend on.
"""
import pytest
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from agents.schemas import (
    EvalEnum,
    FinalVerdictEnum,
    RelevanceCheckerSchema,
    GeneratorSchema,
    EvaluatorSchema,
)


# ==================== ENUM TESTS ====================

class TestEvalEnum:
    """Tests for the PASS/FAIL evaluation enum."""

    def test_pass_value(self):
        assert EvalEnum.PASS.value == "PASS"

    def test_fail_value(self):
        assert EvalEnum.FAIL.value == "FAIL"

    def test_is_string_enum(self):
        """EvalEnum should be a str enum so it serializes to JSON correctly."""
        assert isinstance(EvalEnum.PASS, str)
        assert EvalEnum.PASS == "PASS"

    def test_only_two_values(self):
        assert len(EvalEnum) == 2


class TestFinalVerdictEnum:
    """Tests for the three possible final outcomes."""

    def test_irrelevant_value(self):
        assert FinalVerdictEnum.QUERY_IRRELEVANT.value == "Query is irrelevant"

    def test_passed_value(self):
        assert FinalVerdictEnum.PASSED_EVALUATOR.value == "Final and Correct SQL Query has been generated."

    def test_max_attempts_value(self):
        assert FinalVerdictEnum.MAX_ATTEMPTS.value == "Query could not be generated after multiple attempts."

    def test_exactly_three_values(self):
        assert len(FinalVerdictEnum) == 3


# ==================== SCHEMA TESTS ====================

class TestRelevanceCheckerSchema:
    """Tests for the relevance checker's structured output schema."""

    def test_valid_pass_response(self):
        schema = RelevanceCheckerSchema(
            thoughts="The query is about customers, which exists in the schema.",
            evaluation=EvalEnum.PASS,
            optimized_query="Retrieve all customers created in August 2026."
        )
        assert schema.evaluation == EvalEnum.PASS
        assert schema.optimized_query != ""

    def test_valid_fail_response(self):
        schema = RelevanceCheckerSchema(
            thoughts="The query is about weather, not in our database.",
            evaluation=EvalEnum.FAIL,
            optimized_query=""
        )
        assert schema.evaluation == EvalEnum.FAIL

    def test_requires_all_fields(self):
        """Missing required fields should raise ValidationError."""
        with pytest.raises(Exception):
            RelevanceCheckerSchema(thoughts="test")


class TestGeneratorSchema:
    """Tests for the SQL generator's structured output schema."""

    def test_valid_response(self):
        schema = GeneratorSchema(
            thoughts="I need to join customers and orders.",
            sql="SELECT c.first_name FROM customers c JOIN orders o ON o.customer_id = c.customer_id"
        )
        assert "SELECT" in schema.sql

    def test_requires_sql_field(self):
        with pytest.raises(Exception):
            GeneratorSchema(thoughts="thinking...")


class TestEvaluatorSchema:
    """Tests for the query evaluator's structured output schema."""

    def test_valid_pass_response(self):
        schema = EvaluatorSchema(
            thoughts="The SQL correctly answers the question.",
            evaluation=EvalEnum.PASS,
            feedback=""
        )
        assert schema.evaluation == EvalEnum.PASS

    def test_valid_fail_response(self):
        schema = EvaluatorSchema(
            thoughts="The JOIN condition is wrong.",
            evaluation=EvalEnum.FAIL,
            feedback="Add r.product_id = oi.product_id to the JOIN."
        )
        assert schema.evaluation == EvalEnum.FAIL
        assert schema.feedback != ""
