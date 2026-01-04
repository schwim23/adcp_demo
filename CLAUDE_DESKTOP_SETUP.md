# Claude Desktop Configuration for AdCP Demo

This guide shows how to configure Claude Desktop to use all three MCP servers simultaneously.

## Prerequisites

1. Python virtual environment set up at `/Users/mikeschwimmer/adcp_demo/venv`
2. All dependencies installed (`pip install -r requirements.txt`)
3. `googleads.yaml` configured with your GAM credentials
4. Real GAM advertiser ID obtained (see below)

---

## Step 1: Get Your Real GAM Advertiser ID

Before configuring Claude Desktop, you need to get a real advertiser ID from your GAM account.

### Option A: Use Existing Advertiser

1. Open Claude Desktop with the GAM MCP Server configured
2. Ask Claude: "Use gam_get_advertisers to list all advertisers in my account"
3. Copy the ID of an existing advertiser you want to use for testing

### Option B: Create New Test Advertiser

1. Open Claude Desktop with the GAM MCP Server configured
2. Ask Claude: "Use gam_create_advertiser to create a test advertiser called 'AdCP Demo Buyer'"
3. Copy the returned advertiser ID

### Update Buyer Config

Edit `/Users/mikeschwimmer/adcp_demo/buyer_agent_mcp/config.json`:

```json
{
  "buyer_id": "buyer-techcorp",
  "buyer_name": "TechCorp Inc",
  "gam_advertiser_id": "YOUR_REAL_ADVERTISER_ID_HERE",
  "contact_email": "ads@techcorp.com",
  "default_settings": {
    "currency": "USD",
    "timezone": "America/New_York",
    "preferred_pricing_model": "CPM"
  },
  "budget_limits": {
    "min_campaign_budget": 100,
    "max_campaign_budget": 100000,
    "monthly_cap": 500000
  }
}
```

Replace `YOUR_REAL_ADVERTISER_ID_HERE` with the actual ID (e.g., `5887041927`).

---

## Step 2: Configure Claude Desktop

Locate your Claude Desktop configuration file:

**macOS**: `~/Library/Application Support/Claude/claude_desktop_config.json`

**Windows**: `%APPDATA%\Claude\claude_desktop_config.json`

**Linux**: `~/.config/Claude/claude_desktop_config.json`

### Complete Configuration

Replace the contents with:

```json
{
  "mcpServers": {
    "google-ad-manager": {
      "command": "/Users/mikeschwimmer/adcp_demo/venv/bin/python",
      "args": [
        "/Users/mikeschwimmer/adcp_demo/gam_mcp_server/server.py"
      ],
      "env": {
        "PYTHONPATH": "/Users/mikeschwimmer/adcp_demo"
      }
    },
    "seller-agent": {
      "command": "/Users/mikeschwimmer/adcp_demo/venv/bin/python",
      "args": [
        "/Users/mikeschwimmer/adcp_demo/seller_agent_mcp/server.py"
      ],
      "env": {
        "PYTHONPATH": "/Users/mikeschwimmer/adcp_demo"
      }
    },
    "buyer-agent": {
      "command": "/Users/mikeschwimmer/adcp_demo/venv/bin/python",
      "args": [
        "/Users/mikeschwimmer/adcp_demo/buyer_agent_mcp/server.py"
      ],
      "env": {
        "PYTHONPATH": "/Users/mikeschwimmer/adcp_demo"
      }
    }
  }
}
```

### Configuration Explained

Each MCP server is configured as a separate connector:

1. **google-ad-manager**: Pure GAM API interface
   - Tools: `gam_get_inventory`, `gam_create_order`, `gam_create_line_item`, etc.
   - Used by: Seller Agent (and can be used directly if needed)

2. **seller-agent**: Ad seller business logic
   - Tools: `seller_get_products`, `seller_submit_rfp`, `seller_create_order`
   - Manages product catalog and creates orders in GAM

3. **buyer-agent**: Ad buyer identity
   - Tools: `buyer_get_identity`, `buyer_create_rfp`, `buyer_review_proposal`, `buyer_accept_proposal`
   - Never touches GAM directly, only AdCP protocol

---

## Step 3: Restart Claude Desktop

1. Quit Claude Desktop completely
2. Reopen Claude Desktop
3. The three MCP servers will initialize automatically

### Verify Installation

In a new Claude conversation, ask:

```
Can you list all available MCP tools?
```

You should see tools from all three servers:
- GAM tools (gam_get_inventory, gam_get_advertisers, etc.)
- Seller tools (seller_get_products, seller_submit_rfp, seller_create_order)
- Buyer tools (buyer_get_identity, buyer_create_rfp, buyer_review_proposal, buyer_accept_proposal)

---

## Step 4: Test End-to-End Workflow

### Test 1: Verify Buyer Identity

```
Use buyer_get_identity to show me the configured buyer information.
```

Expected result: Should show buyer_id, buyer_name, and gam_advertiser_id.

### Test 2: View Available Products

```
Use seller_get_products to show me what ad products are available.
```

Expected result: Should show 4 products from the catalog.

### Test 3: Create and Submit RFP

```
I want to create an RFP for a display campaign:
- Campaign name: "Spring 2026 Launch"
- Format: display
- Sizes: 728x90 and 300x250
- Geography: US and CA
- Device types: desktop and mobile
- Content categories: technology and business
- Budget: $5,000 USD
- Impressions goal: 500,000
- Start date: 2026-03-01
- End date: 2026-03-31

Use buyer_create_rfp to create the RFP, then use seller_submit_rfp to get a proposal.
```

Expected result: Claude will create the RFP and receive a proposal with matching products.

### Test 4: Review Proposal

```
Use buyer_review_proposal to analyze the proposal we just received.
```

Expected result: Analysis showing costs, CPM, and recommendations.

### Test 5: Accept Proposal and Create Order

```
Use buyer_accept_proposal to accept the proposal, then use seller_create_order to create the order in GAM.
```

Expected result: Order confirmation with real GAM order ID and line item IDs.

### Test 6: Verify in GAM

```
Use gam_get_orders with the advertiser_id from the buyer config to see the newly created order.
```

Expected result: Should show the order with "AdCP Order" prefix.

---

## Troubleshooting

### Tools Not Showing Up

1. Check Claude Desktop logs (Help → View Logs)
2. Verify Python path is correct for your system
3. Ensure virtual environment has all dependencies installed

### "Failed to load config" Error

1. Verify `buyer_agent_mcp/config.json` exists and has valid JSON
2. Check `seller_agent_mcp/ad_products.json` exists

### GAM API Errors

1. Verify `googleads.yaml` is in the project root
2. Check refresh token is still valid
3. Ensure network code is correct

### "Proposal not found" Error

This happens if you restart the seller agent between submitting RFP and creating order. The seller agent keeps proposals in memory. If this happens, just create a new RFP.

---

## Architecture Reminder

```
User
  ↓
Claude Desktop
  ↓
┌─────────────────────────────────────┐
│  Three Independent MCP Servers      │
├─────────────────────────────────────┤
│                                     │
│  Buyer Agent (AdCP Protocol)        │
│       ↓                             │
│  Seller Agent (AdCP + GAM)          │
│       ↓                             │
│  GAM MCP Server (Pure API)          │
│       ↓                             │
└─────────────────────────────────────┘
  ↓
Google Ad Manager API
```

**Key Principle**: Buyer never touches GAM directly. Only Seller creates orders/line items.

---

## Next Steps

1. ✅ Configure all three MCP servers
2. ✅ Test end-to-end workflow
3. Run multiple campaigns to test different scenarios
4. Experiment with different ad formats (video, native, audio)
5. Try different targeting options
6. Monitor orders in GAM UI

---

## Additional Configuration Options

### Custom Buyer Identity

Create multiple buyer configs for different use cases:

```bash
cp buyer_agent_mcp/config.json buyer_agent_mcp/config_enterprise.json
```

Edit the new config with different buyer_id, buyer_name, and advertiser_id.

To switch configs, update the Claude Desktop config to point to the different file.

### Custom Product Catalogs

Edit `seller_agent_mcp/ad_products.json` to:
- Add new products
- Update pricing
- Change targeting options
- Map to different GAM ad units

Changes take effect after restarting Claude Desktop.

---

**Questions?** Refer to `ARCHITECTURE.md` for detailed system design documentation.
