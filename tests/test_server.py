"""Tests for MoveIt2 MCP server."""

import pytest
from rosclaw_moveit2_mcp import __version__


def test_version():
    """Test version is defined."""
    assert __version__ == "1.0.0"


def test_imports():
    """Test main imports work."""
    from rosclaw_moveit2_mcp import mcp, ROSClawMoveIt2Client, MoveItActionResult
    assert mcp is not None
    assert ROSClawMoveIt2Client is not None
    assert MoveItActionResult is not None
