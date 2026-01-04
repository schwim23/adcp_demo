# GAM AdCP Demo System

End-to-end demonstration of agentic AI ad buying using the AdCP (Ad Context Protocol) protocol, demo buyer and seller AI agents and Google Ad Manager.

## Overview

This project implements a complete programmatic advertising workflow using three independent MCP (Model Context Protocol) servers that communicate via the AdCP protocol:

1. **GAM MCP Server** - Pure API interface to Google Ad Manager
2. **Seller Agent** - Ad seller business logic, product catalog, and proposal generation
3. **Buyer Agent** - Ad buyer identity, campaign creation, and RFP management

```
┌─────────────────┐
│  Buyer Agent    │ ← Represents advertiser, creates campaigns
└────────┬────────┘
         │ AdCP Protocol (RFP → Proposal → Order)
         ▼
┌─────────────────┐
│  Seller Agent   │ ← Manages products, generates proposals
└────────┬────────┘
         │ GAM API Calls
         ▼
┌─────────────────┐
│ GAM MCP Server  │ ← Pure GAM API interface
└────────┬────────┘
         │
         ▼
  Google Ad Manager
```

## Key Features

- **Complete AdCP Protocol Implementation** - Following the official AdCP specification
- **Modular Architecture** - Three independent MCP servers, each with clear responsibilities
- **Real GAM Integration** - Creates actual orders and line items in Google Ad Manager
- **Configurable Buyer Identity** - Use real GAM advertiser IDs, no fake data
- **Product Catalog** - Demo ad products mapped to real GAM inventory
- **End-to-End Workflow** - From RFP creation to order confirmation

## Quick Start

### 1. Installation

```bash
cd /Users/mikeschwimmer/adcp_demo
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### 2. Configure GAM API

Create `googleads.yaml` in the project root:

```yaml
ad_manager:
  application_name: GAM-MCP-Server
  network_code: 'YOUR_NETWORK_CODE'
  client_id: YOUR_CLIENT_ID
  client_secret: YOUR_CLIENT_SECRET
  refresh_token: YOUR_REFRESH_TOKEN
```

See [SETUP.md](SETUP.md) for detailed instructions on getting these credentials.

### 3. Configure Buyer Identity

Edit `buyer_agent_mcp/config.json` with your real GAM IDs:

```json
{
  "buyer_id": "buyer-techcorp",
  "buyer_name": "TechCorp Inc",
  "gam_advertiser_id": "YOUR_GAM_ADVERTISER_ID",
  "gam_trafficker_id": "YOUR_GAM_TRAFFICKER_ID",
  "trafficker_info": {
    "email": "your.email@gmail.com",
    "user_id": "YOUR_GAM_TRAFFICKER_ID",
    "name": "Your Name"
  },
  ...
}
```

**How to get these IDs:**
- **Advertiser ID**: GAM → Admin → Companies → Select advertiser → ID in URL
- **Trafficker ID**: GAM → Admin → Users → Select your user → ID in URL or use `gam_get_users` tool

### 4. Configure Claude Desktop

Add all three MCP servers to `~/Library/Application Support/Claude/claude_desktop_config.json`:

```json
{
  "mcpServers": {
    "google-ad-manager": {
      "command": "/Users/mikeschwimmer/adcp_demo/venv/bin/python",
      "args": ["/Users/mikeschwimmer/adcp_demo/gam_mcp_server/server.py"],
      "env": {"PYTHONPATH": "/Users/mikeschwimmer/adcp_demo"}
    },
    "seller-agent": {
      "command": "/Users/mikeschwimmer/adcp_demo/venv/bin/python",
      "args": ["/Users/mikeschwimmer/adcp_demo/seller_agent_mcp/server.py"],
      "env": {"PYTHONPATH": "/Users/mikeschwimmer/adcp_demo"}
    },
    "buyer-agent": {
      "command": "/Users/mikeschwimmer/adcp_demo/venv/bin/python",
      "args": ["/Users/mikeschwimmer/adcp_demo/buyer_agent_mcp/server.py"],
      "env": {"PYTHONPATH": "/Users/mikeschwimmer/adcp_demo"}
    }
  }
}
```

### 5. Test It

Restart Claude Desktop, then ask:

```
I want to run a $5,000 display campaign targeting US desktop users.
Use the buyer and seller agents to create an RFP, get a proposal, and create the order in GAM.
```

## Available MCP Tools

### Buyer Agent Tools

- `buyer_get_identity` - Get buyer configuration and GAM advertiser ID
- `buyer_create_rfp` - Create Request for Proposal with campaign requirements
- `buyer_review_proposal` - Analyze proposal from seller
- `buyer_accept_proposal` - Accept proposal and generate Order

### Seller Agent Tools

- `seller_get_products` - List available ad products from catalog
- `seller_submit_rfp` - Process RFP and generate proposal
- `seller_create_order` - Create order and line items in GAM

### GAM Tools

- `gam_get_inventory` - List ad units
- `gam_get_advertisers` - List advertisers
- `gam_create_advertiser` - Create new advertiser
- `gam_get_orders` - List orders
- `gam_create_order` - Create order in GAM
- `gam_get_line_items` - List line items
- `gam_create_line_item` - Create line item in GAM
- `gam_get_users` - List active users

## Documentation

- **[SETUP.md](SETUP.md)** - Complete setup guide with prerequisites and installation
- **[ARCHITECTURE.md](ARCHITECTURE.md)** - System architecture and design decisions
- **[CLAUDE_DESKTOP_SETUP.md](CLAUDE_DESKTOP_SETUP.md)** - Claude Desktop configuration and testing

## Project Structure

```
adcp_demo/
├── README.md                      # This file
├── SETUP.md                       # Setup guide
├── ARCHITECTURE.md                # Architecture documentation
├── CLAUDE_DESKTOP_SETUP.md        # Claude Desktop config guide
├── requirements.txt               # Python dependencies
├── googleads.yaml                 # GAM API credentials
├── .env                           # Environment variables
│
├── gam_mcp_server/                # Module 1: Pure GAM API
│   ├── server.py                  # GAM MCP server (10 tools)
│   └── README.md                  # GAM server docs
│
├── seller_agent_mcp/              # Module 2: Seller Agent
│   ├── server.py                  # Seller MCP server (3 tools)
│   ├── ad_products.json           # Product catalog
│   └── adcp_protocol.py           # AdCP protocol schemas
│
└── buyer_agent_mcp/               # Module 3: Buyer Agent
    ├── server.py                  # Buyer MCP server (4 tools)
    ├── config.json                # Buyer configuration
    └── adcp_protocol.py           # AdCP protocol schemas
```

## How It Works

### 1. Buyer Creates Campaign

The buyer agent (representing an advertiser) creates a campaign brief and generates an RFP:

```python
buyer_create_rfp(
    campaign_name="Spring 2026 Launch",
    format="display",
    sizes='[{"width": 728, "height": 90}]',
    geography='["US"]',
    budget_usd=5000,
    impressions_goal=500000,
    ...
)
```

### 2. Seller Generates Proposal

The seller agent receives the RFP, matches products from its catalog, and generates a proposal:

```python
seller_submit_rfp(rfp_json)
# Returns proposal with:
# - Matched products
# - Pricing (CPM rates)
# - Total cost
# - Line item details
```

### 3. Buyer Reviews and Accepts

The buyer agent reviews the proposal and decides to accept:

```python
buyer_review_proposal(proposal_json)
# Returns analysis with recommendations

buyer_accept_proposal(proposal_id, proposal_json)
# Returns Order with buyer's GAM advertiser ID
```

### 4. Seller Creates Order in GAM

The seller agent creates the actual order in Google Ad Manager:

```python
seller_create_order(
    proposal_id,
    order_json,
    advertiser_id  # Buyer's real GAM advertiser ID
)
# Creates:
# - Order in GAM
# - Line items with targeting
# - Creative placeholders
# Returns OrderConfirmation with real GAM IDs
```

## Key Design Principles

### Separation of Concerns

- **GAM MCP Server**: No business logic, pure API wrappers
- **Seller Agent**: Product management and proposal generation
- **Buyer Agent**: Campaign creation and buyer identity

### AdCP Protocol Compliance

All inter-agent communication follows the [AdCP specification](https://github.com/adcontextprotocol/adcp):
- Request for Proposal (RFP)
- Proposal Response
- Order
- Order Confirmation

### Real GAM Integration

- Uses buyer's actual GAM advertiser ID
- Creates real orders and line items
- No fake or placeholder data in production

### Modularity

- Each MCP server runs independently
- Can be used separately or together
- Configurable via JSON files

## Configuration Files

### buyer_agent_mcp/config.json

Buyer identity and settings:
- `buyer_id`: Unique buyer identifier
- `buyer_name`: Display name
- `gam_advertiser_id`: **Real GAM advertiser ID** (required)
- `default_settings`: Pricing model, currency, timezone
- `budget_limits`: Campaign budget constraints

### seller_agent_mcp/ad_products.json

Product catalog with:
- Product IDs and names
- GAM ad unit mappings
- Pricing (CPM rates)
- Available sizes
- Targeting capabilities
- Formats (display, video, native, audio)

## Requirements

- Python 3.8+
- Google Ad Manager account with API access
- Google Cloud Console project with Ad Manager API enabled
- OAuth 2.0 credentials (client ID, client secret, refresh token)
- Claude Desktop (latest version)

## Troubleshooting

### Tools Not Appearing

1. Check Claude Desktop logs (Help → View Logs)
2. Verify Python path in config
3. Test server manually: `python gam_mcp_server/server.py`

### GAM API Errors

1. Verify `googleads.yaml` credentials
2. Check API is enabled in Google Cloud Console
3. Ensure refresh token is valid

### Order Creation Fails

1. Verify advertiser ID in buyer config is real
2. Check advertiser exists: use `gam_get_advertisers`
3. Ensure you have permission to create orders

See [SETUP.md](SETUP.md) for detailed troubleshooting.

## Development Status

- ✅ GAM MCP Server - Complete
- ✅ Seller Agent MCP Server - Complete
- ✅ Buyer Agent MCP Server - Complete
- ✅ AdCP Protocol Implementation - Complete
- ✅ Real GAM Integration - Complete
- ✅ End-to-End Testing - Ready
- ⏳ GitHub Repository Setup - Pending
- ⏳ CI/CD Pipeline - Pending

## AdCP Protocol Reference

This implementation follows the official AdCP specification:

**Repository**: https://github.com/adcontextprotocol/adcp

**Message Types Implemented**:
- `request_for_proposal` - Campaign requirements from buyer
- `proposal` - Product offerings from seller
- `order` - Order acceptance from buyer
- `order_confirmation` - Order creation confirmation from seller

## Testing

### Quick Test

In Claude Desktop:

```
1. Show me the buyer identity
2. What ad products are available?
3. Create an RFP for a $1000 display campaign
4. Submit it to the seller
5. Review the proposal
6. Accept and create the order
```

### Verify in GAM

1. Log into Google Ad Manager
2. Go to Delivery → Orders
3. Look for "AdCP Order" prefix
4. Verify line items and targeting

## Contributing

This is a demonstration project for the AdCP protocol. Feel free to:
- Fork and experiment
- Add new features
- Improve documentation
- Report issues

## License

MIT License - See LICENSE file for details

## Resources

- [AdCP Protocol](https://github.com/adcontextprotocol/adcp)
- [Model Context Protocol](https://modelcontextprotocol.io/)
- [Google Ad Manager API](https://developers.google.com/ad-manager)
- [FastMCP Documentation](https://github.com/jlowin/fastmcp)

---

**Ready to get started?** Follow [SETUP.md](SETUP.md) for complete installation instructions.
