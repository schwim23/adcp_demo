# GAM MCP Server

Pure Model Context Protocol (MCP) interface to Google Ad Manager API.

## Purpose

This module provides **low-level, direct access** to GAM API operations through MCP tools. It contains **no business logic** - only API wrappers that any LLM can use to interact with GAM.

## Available Tools

### Inventory
- `gam_get_inventory()` - List ad units

### Companies/Advertisers
- `gam_get_advertisers()` - List advertisers
- `gam_create_advertiser(name, comment)` - Create advertiser

### Orders
- `gam_get_orders(advertiser_id?)` - List orders
- `gam_create_order(name, advertiser_id, trafficker_id, start_date, end_date, notes?)` - Create order

### Line Items
- `gam_get_line_items(order_id?)` - List line items
- `gam_create_line_item(...)` - Create line item with targeting

### Users
- `gam_get_users()` - List active users

## Configuration

Requires `googleads.yaml` in parent directory with:
```yaml
ad_manager:
  application_name: GAM-MCP-Server
  network_code: 'YOUR_NETWORK_CODE'
  client_id: YOUR_CLIENT_ID
  client_secret: YOUR_CLIENT_SECRET
  refresh_token: YOUR_REFRESH_TOKEN
```

## Usage

### Standalone
```bash
python gam_mcp_server/server.py
```

### With Claude Desktop
Add to `claude_desktop_config.json`:
```json
{
  "mcpServers": {
    "google-ad-manager": {
      "command": "/path/to/venv/bin/python",
      "args": ["/path/to/gam_mcp_server/server.py"]
    }
  }
}
```

## Design Principles

1. **No Business Logic** - Pure API wrappers only
2. **Direct Mapping** - Each tool maps to GAM API operations
3. **Transparent** - Returns raw GAM data as JSON
4. **Stateless** - No caching or session management
5. **Composable** - Tools can be combined by higher-level agents

## Used By

- Seller Agent (creates orders/line items)
- Buyer Agent (queries inventory/orders)
- Any LLM that needs GAM access
