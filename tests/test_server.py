"""
Tests for the MCP server setup and tool registration.
"""

import pytest


class TestServerSetup:
    def test_server_name(self, mcp_server):
        assert mcp_server.name == "cn-financial-mcp"

    def test_all_42_tools_registered(self, mcp_server):
        tools = mcp_server._tool_manager._tools
        assert len(tools) == 42, f"Expected 42 tools, got {len(tools)}"

    def test_v01_tools_present(self, mcp_server):
        """V0.1 company info + price data tools (8 tools)."""
        tools = mcp_server._tool_manager._tools
        v01_tools = [
            "search_stock",
            "get_company_info",
            "get_company_profile",
            "get_competitors",
            "get_realtime_quote",
            "get_historical_price",
            "get_market_capitalization",
            "get_stock_list",
        ]
        for tool_name in v01_tools:
            assert tool_name in tools, f"V0.1 tool '{tool_name}' not registered"

    def test_v02_tools_present(self, mcp_server):
        """V0.2 financial statements + valuation tools (12 tools)."""
        tools = mcp_server._tool_manager._tools
        v02_tools = [
            "get_income_statement",
            "get_balance_sheet",
            "get_cash_flow_statement",
            "get_financial_line_item",
            "get_financial_indicators",
            "get_growth_rates",
            "get_per_share_data",
            "get_segments_revenue",
            "get_valuation_metrics",
            "get_dividend_data",
            "get_institutional_holdings",
            "get_analyst_rating",
        ]
        for tool_name in v02_tools:
            assert tool_name in tools, f"V0.2 tool '{tool_name}' not registered"

    def test_v03_tools_present(self, mcp_server):
        """V0.3 industry + market + news tools (14 tools)."""
        tools = mcp_server._tool_manager._tools
        v03_tools = [
            "get_industry_list",
            "get_industry_stocks",
            "get_concept_list",
            "get_sector_fund_flow",
            "get_industry_pe",
            "get_market_overview",
            "get_money_flow",
            "get_north_bound_flow",
            "get_limit_up_down",
            "get_dragon_tiger",
            "get_stock_news",
            "get_financial_calendar",
            "get_company_announcements",
            "search_news",
        ]
        for tool_name in v03_tools:
            assert tool_name in tools, f"V0.3 tool '{tool_name}' not registered"

    def test_v04_tools_present(self, mcp_server):
        """V0.4 macro & FX tools (8 tools)."""
        tools = mcp_server._tool_manager._tools
        v04_tools = [
            "get_macro_gdp",
            "get_macro_cpi",
            "get_macro_pmi",
            "get_macro_money_supply",
            "get_fx_rate",
            "get_bond_yield_curve",
            "get_margin_trading",
            "get_insider_trading",
        ]
        for tool_name in v04_tools:
            assert tool_name in tools, f"V0.4 tool '{tool_name}' not registered"

    def test_tool_count_per_version(self, mcp_server):
        """Verify tool counts match the plan: 8+12+14+8 = 42."""
        tools = mcp_server._tool_manager._tools
        assert len(tools) == 8 + 12 + 14 + 8


class TestDockerAndCliEntrypoint:
    def test_cli_http_sets_mcp_settings_host_and_port(self, monkeypatch):
        from types import SimpleNamespace
        from unittest.mock import MagicMock
        import sys

        from cn_financial_mcp import __main__ as cli_main
        import cn_financial_mcp.server as server_mod

        fake_settings = SimpleNamespace(host="127.0.0.1", port=8000)
        fake_mcp = SimpleNamespace(settings=fake_settings, run=MagicMock())

        monkeypatch.setattr(server_mod, "mcp", fake_mcp)
        monkeypatch.setattr(
            sys,
            "argv",
            ["cn_financial_mcp", "--http", "--host", "0.0.0.0", "--port", "9123"],
        )

        cli_main.main()

        assert fake_mcp.settings.host == "0.0.0.0"
        assert fake_mcp.settings.port == 9123
        fake_mcp.run.assert_called_once_with(transport="sse")

    def test_docker_compose_healthcheck_uses_sse_endpoint(self):
        from pathlib import Path

        dc_text = (Path(__file__).resolve().parent.parent / "docker-compose.yml").read_text(encoding="utf-8")
        assert "http://localhost:8000/sse" in dc_text
        assert "http://localhost:8000/mcp" not in dc_text
