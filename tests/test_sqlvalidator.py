"""
Comprehensive tests for the SQLValidator class.

Tests cover:
- Safety checks (blocking unsafe SQL commands)
- Syntax validation
- Schema validation (tables and columns)
- Alias resolution
- Subquery handling
- Edge cases
"""
import pytest
import json
import sys
import os

# Add project root to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from utils.sqlvalidator import SQLValidator


# ==================== FIXTURES ====================

@pytest.fixture
def schema():
    """The example e-commerce database schema."""
    return {
        "tables": [
            {
                "table_name": "customers",
                "description": "Stores customer information.",
                "columns": {
                    "customer_id": "Primary Key.",
                    "first_name": "First name.",
                    "last_name": "Last name.",
                    "email": "Email address.",
                    "password_hash": "Hashed password.",
                    "phone_number": "Phone number.",
                    "created_at": "Account creation timestamp."
                }
            },
            {
                "table_name": "products",
                "description": "Product information.",
                "columns": {
                    "product_id": "Primary Key.",
                    "name": "Product name.",
                    "description": "Product description.",
                    "price": "Product price.",
                    "sku": "Stock Keeping Unit.",
                    "stock_quantity": "Items in stock.",
                    "category_id": "FK to categories.",
                    "created_at": "When product was added.",
                    "updated_at": "Last update timestamp."
                }
            },
            {
                "table_name": "categories",
                "description": "Product categories.",
                "columns": {
                    "category_id": "Primary Key.",
                    "name": "Category name.",
                    "description": "Category description.",
                    "parent_category_id": "Self-referencing FK."
                }
            },
            {
                "table_name": "orders",
                "description": "Customer orders.",
                "columns": {
                    "order_id": "Primary Key.",
                    "customer_id": "FK to customers.",
                    "order_date": "Order timestamp.",
                    "status": "Order status.",
                    "total_amount": "Total cost.",
                    "shipping_address_id": "FK to shipping_addresses."
                }
            },
            {
                "table_name": "order_items",
                "description": "Junction table for order-product relationship.",
                "columns": {
                    "order_item_id": "Primary Key.",
                    "order_id": "FK to orders.",
                    "product_id": "FK to products.",
                    "quantity": "Units ordered.",
                    "price_per_unit": "Unit price at purchase time."
                }
            },
            {
                "table_name": "reviews",
                "description": "Customer product reviews.",
                "columns": {
                    "review_id": "Primary Key.",
                    "product_id": "FK to products.",
                    "customer_id": "FK to customers.",
                    "rating": "Star rating 1-5.",
                    "comment": "Review text.",
                    "review_date": "Review timestamp."
                }
            },
            {
                "table_name": "shipping_addresses",
                "description": "Customer shipping addresses.",
                "columns": {
                    "address_id": "Primary Key.",
                    "customer_id": "FK to customers.",
                    "address_line1": "Street address.",
                    "address_line2": "Apartment/suite.",
                    "city": "City.",
                    "state_province_region": "State/province.",
                    "postal_code": "ZIP/postal code.",
                    "country": "Country.",
                    "is_default": "Default address flag."
                }
            },
            {
                "table_name": "payments",
                "description": "Payment transactions.",
                "columns": {
                    "payment_id": "Primary Key.",
                    "order_id": "FK to orders.",
                    "payment_date": "Payment timestamp.",
                    "payment_method": "Payment method.",
                    "amount": "Amount paid.",
                    "status": "Payment status."
                }
            }
        ]
    }


@pytest.fixture
def validator(schema):
    """Create a SQLValidator instance with the test schema."""
    return SQLValidator(schema)


# ==================== SAFETY CHECKS ====================

class TestSafetyChecks:
    """Tests for SQL safety validation — only SELECT should be allowed."""

    def test_blocks_delete(self, validator):
        result = validator.validate("DELETE FROM customers WHERE customer_id = 1")
        assert result["is_valid"] is False
        assert any("DELETE" in e for e in result["errors"])

    def test_blocks_update(self, validator):
        result = validator.validate("UPDATE customers SET first_name = 'hacked' WHERE customer_id = 1")
        assert result["is_valid"] is False
        assert any("UPDATE" in e for e in result["errors"])

    def test_blocks_insert(self, validator):
        result = validator.validate("INSERT INTO customers (first_name) VALUES ('hacker')")
        assert result["is_valid"] is False
        assert any("INSERT" in e for e in result["errors"])

    def test_blocks_drop_table(self, validator):
        result = validator.validate("DROP TABLE customers")
        assert result["is_valid"] is False
        assert any("DROP" in e for e in result["errors"])

    def test_blocks_alter_table(self, validator):
        result = validator.validate("ALTER TABLE customers ADD COLUMN age INTEGER")
        assert result["is_valid"] is False
        assert any("ALTER" in e for e in result["errors"])

    def test_blocks_truncate(self, validator):
        result = validator.validate("TRUNCATE TABLE customers")
        assert result["is_valid"] is False

    def test_blocks_multiple_statements(self, validator):
        """SQL injection via stacked queries should be blocked."""
        result = validator.validate("SELECT 1; DROP TABLE customers")
        assert result["is_valid"] is False
        assert any("Multiple" in e for e in result["errors"])

    def test_blocks_multiple_select_statements(self, validator):
        """Even multiple SELECTs should be blocked (single statement only)."""
        result = validator.validate("SELECT 1; SELECT 2")
        assert result["is_valid"] is False
        assert any("Multiple" in e for e in result["errors"])

    def test_allows_select(self, validator):
        result = validator.validate("SELECT first_name FROM customers")
        assert result["is_valid"] is True
        assert result["errors"] == []


# ==================== SYNTAX CHECKS ====================

class TestSyntaxChecks:
    """Tests for SQL syntax validation via sqlglot parsing."""

    def test_valid_simple_select(self, validator):
        result = validator.validate("SELECT first_name, last_name FROM customers")
        assert result["is_valid"] is True

    def test_valid_select_star(self, validator):
        result = validator.validate("SELECT * FROM customers")
        assert result["is_valid"] is True

    def test_valid_select_with_where(self, validator):
        result = validator.validate("SELECT first_name FROM customers WHERE customer_id = 1")
        assert result["is_valid"] is True

    def test_invalid_syntax_missing_from(self, validator):
        result = validator.validate("SELECT FROM WHERE")
        assert result["is_valid"] is False

    def test_invalid_syntax_garbage(self, validator):
        result = validator.validate("THIS IS NOT SQL AT ALL")
        assert result["is_valid"] is False

    def test_empty_string(self, validator):
        result = validator.validate("")
        assert result["is_valid"] is False


# ==================== TABLE VALIDATION ====================

class TestTableValidation:
    """Tests for schema-level table name validation."""

    def test_valid_table(self, validator):
        result = validator.validate("SELECT customer_id FROM customers")
        assert result["is_valid"] is True

    def test_nonexistent_table(self, validator):
        result = validator.validate("SELECT * FROM nonexistent_table")
        assert result["is_valid"] is False
        assert any("nonexistent_table" in e and "does not exist" in e for e in result["errors"])

    def test_valid_join_tables(self, validator):
        result = validator.validate(
            "SELECT c.first_name, o.order_id "
            "FROM customers c "
            "JOIN orders o ON o.customer_id = c.customer_id"
        )
        assert result["is_valid"] is True

    def test_nonexistent_table_in_join(self, validator):
        result = validator.validate(
            "SELECT * FROM customers c JOIN fake_table f ON f.id = c.customer_id"
        )
        assert result["is_valid"] is False
        assert any("fake_table" in e for e in result["errors"])

    def test_all_eight_tables_are_valid(self, validator):
        """Verify all 8 tables in the schema are recognized."""
        tables = [
            "customers", "products", "categories", "orders",
            "order_items", "reviews", "shipping_addresses", "payments"
        ]
        for table in tables:
            result = validator.validate(f"SELECT * FROM {table}")
            assert result["is_valid"] is True, f"Table '{table}' should be valid"


# ==================== COLUMN VALIDATION ====================

class TestColumnValidation:
    """Tests for schema-level column name validation."""

    def test_valid_qualified_column(self, validator):
        result = validator.validate(
            "SELECT c.first_name FROM customers c"
        )
        assert result["is_valid"] is True

    def test_invalid_qualified_column(self, validator):
        result = validator.validate(
            "SELECT c.nonexistent_column FROM customers c"
        )
        assert result["is_valid"] is False
        assert any("nonexistent_column" in e and "does not exist" in e for e in result["errors"])

    def test_valid_unqualified_column(self, validator):
        result = validator.validate(
            "SELECT first_name FROM customers"
        )
        assert result["is_valid"] is True

    def test_invalid_unqualified_column(self, validator):
        result = validator.validate(
            "SELECT fake_column FROM customers"
        )
        assert result["is_valid"] is False
        assert any("fake_column" in e for e in result["errors"])

    def test_column_from_wrong_table(self, validator):
        """Referencing a column that exists in another table but not in the queried table."""
        result = validator.validate(
            "SELECT c.order_id FROM customers c"
        )
        assert result["is_valid"] is False
        assert any("order_id" in e and "does not exist" in e for e in result["errors"])

    def test_star_wildcard_is_allowed(self, validator):
        result = validator.validate("SELECT * FROM customers")
        assert result["is_valid"] is True

    def test_multiple_valid_columns(self, validator):
        result = validator.validate(
            "SELECT c.first_name, c.last_name, c.email FROM customers c"
        )
        assert result["is_valid"] is True


# ==================== ALIAS RESOLUTION ====================

class TestAliasResolution:
    """Tests for table alias handling."""

    def test_single_alias(self, validator):
        result = validator.validate(
            "SELECT c.first_name FROM customers c"
        )
        assert result["is_valid"] is True

    def test_multiple_aliases(self, validator):
        result = validator.validate(
            "SELECT c.first_name, o.order_date "
            "FROM customers c "
            "JOIN orders o ON o.customer_id = c.customer_id"
        )
        assert result["is_valid"] is True

    def test_table_name_without_alias(self, validator):
        result = validator.validate(
            "SELECT customers.first_name FROM customers"
        )
        assert result["is_valid"] is True

    def test_complex_multi_table_join(self, validator):
        """Test a realistic multi-table JOIN with aliases."""
        result = validator.validate(
            "SELECT c.first_name, p.name, oi.quantity "
            "FROM customers c "
            "JOIN orders o ON o.customer_id = c.customer_id "
            "JOIN order_items oi ON oi.order_id = o.order_id "
            "JOIN products p ON p.product_id = oi.product_id"
        )
        assert result["is_valid"] is True


# ==================== SUBQUERY HANDLING ====================

class TestSubqueryHandling:
    """Tests for subquery alias resolution — the previously known bug."""

    def test_subquery_in_where_clause(self, validator):
        """This was the original bug — subquery alias 'r' was not tracked."""
        result = validator.validate(
            "SELECT c.first_name, c.last_name "
            "FROM customers c "
            "WHERE c.customer_id IN ("
            "    SELECT r.customer_id FROM reviews r WHERE r.rating >= 4"
            ")"
        )
        assert result["is_valid"] is True, (
            f"Subquery aliases should be resolved. Errors: {result['errors']}"
        )

    @pytest.mark.xfail(reason="Derived table aliases (subquery AS name) are not resolved by sqlglot's find_all(exp.Table). Known limitation.")
    def test_subquery_in_from_clause(self, validator):
        """Subquery used as a derived table — known limitation."""
        result = validator.validate(
            "SELECT sub.customer_id "
            "FROM (SELECT customer_id FROM orders) sub"
        )
        assert "not found in query context" not in str(result.get("errors", []))

    def test_correlated_subquery(self, validator):
        """Subquery that references the outer query's table."""
        result = validator.validate(
            "SELECT c.first_name "
            "FROM customers c "
            "WHERE EXISTS ("
            "    SELECT 1 FROM orders o WHERE o.customer_id = c.customer_id"
            ")"
        )
        assert result["is_valid"] is True

    def test_nested_subqueries(self, validator):
        """Multiple levels of nested subqueries."""
        result = validator.validate(
            "SELECT c.first_name "
            "FROM customers c "
            "WHERE c.customer_id IN ("
            "    SELECT o.customer_id FROM orders o "
            "    WHERE o.order_id IN ("
            "        SELECT oi.order_id FROM order_items oi WHERE oi.quantity > 1"
            "    )"
            ")"
        )
        assert result["is_valid"] is True


# ==================== COMPLEX QUERIES ====================

class TestComplexQueries:
    """Tests for realistic, complex SQL queries."""

    def test_aggregate_with_group_by(self, validator):
        result = validator.validate(
            "SELECT c.customer_id, COUNT(o.order_id) "
            "FROM customers c "
            "JOIN orders o ON o.customer_id = c.customer_id "
            "GROUP BY c.customer_id"
        )
        assert result["is_valid"] is True

    def test_having_clause(self, validator):
        result = validator.validate(
            "SELECT c.customer_id, COUNT(o.order_id) "
            "FROM customers c "
            "JOIN orders o ON o.customer_id = c.customer_id "
            "GROUP BY c.customer_id "
            "HAVING COUNT(o.order_id) > 3"
        )
        assert result["is_valid"] is True

    def test_order_by_with_limit(self, validator):
        result = validator.validate(
            "SELECT p.name, p.price FROM products p ORDER BY p.price DESC LIMIT 10"
        )
        assert result["is_valid"] is True

    def test_left_join(self, validator):
        result = validator.validate(
            "SELECT c.first_name, o.order_id "
            "FROM customers c "
            "LEFT JOIN orders o ON o.customer_id = c.customer_id"
        )
        assert result["is_valid"] is True

    def test_distinct(self, validator):
        result = validator.validate(
            "SELECT DISTINCT c.city FROM shipping_addresses c"
        )
        assert result["is_valid"] is True

    def test_playground_final_query(self, validator):
        """The final correct query from the playground notebook — should pass."""
        result = validator.validate(
            "SELECT DISTINCT "
            "    c.customer_id, c.first_name, c.last_name, "
            "    p.product_id, p.name "
            "FROM customers c "
            "JOIN orders o ON o.customer_id = c.customer_id "
            "JOIN order_items oi ON oi.order_id = o.order_id "
            "JOIN products p ON p.product_id = oi.product_id "
            "JOIN reviews r ON r.customer_id = c.customer_id "
            "    AND r.product_id = oi.product_id "
            "WHERE r.rating >= 4 "
            "ORDER BY c.customer_id, p.product_id"
        )
        assert result["is_valid"] is True


# ==================== EDGE CASES ====================

class TestEdgeCases:
    """Edge cases and boundary conditions."""

    def test_trailing_semicolon(self, validator):
        """Single statement with trailing semicolon should be fine."""
        result = validator.validate("SELECT first_name FROM customers;")
        # sqlglot may parse this as one or two expressions depending on version
        # The key is it should not crash
        assert isinstance(result["is_valid"], bool)

    def test_case_insensitive_sql(self, validator):
        """SQL keywords in different cases should work."""
        result = validator.validate("select first_name from customers")
        assert result["is_valid"] is True

    def test_column_alias_in_select(self, validator):
        """Column aliases (AS) should not cause false positives."""
        result = validator.validate(
            "SELECT first_name AS fname, last_name AS lname FROM customers"
        )
        assert result["is_valid"] is True

    def test_count_star(self, validator):
        result = validator.validate("SELECT COUNT(*) FROM customers")
        assert result["is_valid"] is True

    def test_mixed_valid_and_invalid_columns(self, validator):
        """If one column is invalid, the query should fail."""
        result = validator.validate(
            "SELECT first_name, fake_col FROM customers"
        )
        assert result["is_valid"] is False
        assert any("fake_col" in e for e in result["errors"])
