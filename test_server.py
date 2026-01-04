#!/usr/bin/env python3
"""
Quick test script to verify the MCP server works.
"""

import sys
import os

# Set a mock network code for testing
os.environ["GAM_NETWORK_CODE"] = "12345678"

# Import the server
from server import mcp

print("✓ Server imported successfully")
print(f"✓ Server name: {mcp.name}")
print(f"✓ Tools registered: {len(mcp._tool_manager._tools)}")

# List available tools
print("\n Available tools:")
for tool_name in mcp._tool_manager._tools.keys():
    print(f"  - {tool_name}")

print("\n✓ Server is ready!")
print("\nNext step: Run the authentication setup:")
print("  python setup_auth.py")
