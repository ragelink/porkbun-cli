"""Unit tests for domain check price handling."""

from unittest.mock import patch

from click.testing import CliRunner

from porkbun.commands.domains import (
    check,
    compare_tld_prices,
    print_check_summary,
)


def test_parse_price_accepts_thousands_separator():
    from porkbun.commands.domains import parse_price

    assert parse_price("2,060.25") == 2060.25
    assert parse_price("$2,060.25") == 2060.25
    assert parse_price("11.08") == 11.08
    assert parse_price(12) == 12.0
    assert parse_price("N/A") is None
    assert parse_price(None) is None


def test_compare_tld_prices_handles_four_figure_prices():
    tld_pricing = {
        "com": {"registration": "11.08"},
        "vip": {"registration": "2,060.25"},
        "org": {"registration": "12.25"},
    }

    comparisons = compare_tld_prices("pangoroll.com", tld_pricing)

    assert [c["tld"] for c in comparisons] == ["com", "org", "vip"]


def test_check_command_keeps_comparison_table_with_comma_price():
    runner = CliRunner()
    tld_pricing = {
        "com": {"registration": "11.08"},
        "vip": {"registration": "2,060.25"},
    }
    check_response = {
        "status": "SUCCESS",
        "response": {"avail": "yes", "price": "11.08"},
    }

    with patch("porkbun.commands.domains.get_tld_pricing", return_value=tld_pricing), \
         patch("porkbun.commands.domains.make_request", return_value=check_response), \
         patch("porkbun.commands.domains.print_suggestions"):
        result = runner.invoke(check, ["pangoroll.com"])

    assert result.exit_code == 0
    assert "Error checking domain" not in result.output
    assert "TLD Price Comparison" in result.output
    assert "2,060.25" in result.output


def test_summary_total_accepts_comma_price(capsys):
    results = [
        {
            "domain": "heavy.vip",
            "success": True,
            "available": True,
            "price": "2,060.25",
            "error": None,
        }
    ]

    print_check_summary(results)

    output = capsys.readouterr().out
    assert "$2060.25" in output
