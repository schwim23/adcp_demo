# Quick Start Guide

Get the GAM AdCP Demo System running in 15 minutes.

## Prerequisites Checklist

- [ ] Google Ad Manager account with API access
- [ ] Google Cloud Console project with Ad Manager API enabled
- [ ] OAuth 2.0 credentials (client ID, client secret, refresh token)
- [ ] Python 3.8+ installed
- [ ] Claude Desktop installed

## Step-by-Step Setup

### 1. Install Dependencies (2 minutes)

```bash
cd /Users/mikeschwimmer/adcp_demo
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### 2. Configure GAM API (5 minutes)

Create `googleads.yaml`:

```yaml
ad_manager:
  application_name: GAM-MCP-Server
  network_code: 'YOUR_NETWORK_CODE'
  client_id: YOUR_CLIENT_ID
  client_secret: YOUR_CLIENT_SECRET
  refresh_token: YOUR_REFRESH_TOKEN
```

**Where to get these values:**
- Network code: GAM → Admin → Global Settings
- OAuth credentials: Google Cloud Console → APIs & Services → Credentials
- Refresh token: Run OAuth flow (see SETUP.md for details)

### 3. Get Your GAM IDs (3 minutes)

You need two IDs from your GAM account:

**Advertiser ID:**
1. Log into Google Ad Manager
2. Admin → Companies → Type: Advertiser
3. Click on an advertiser
4. Copy ID from URL (e.g., `companyId=5970944288`)

**Trafficker/User ID:**
1. Admin → Users
2. Click on your user
3. Copy ID from URL (e.g., `userId=54879767`)

Or use Claude Desktop after setup: `Use gam_get_users to list all users`

### 4. Configure Buyer Agent (2 minutes)

Copy the example config and edit it:

```bash
cp buyer_agent_mcp/config.json.example buyer_agent_mcp/config.json
```

Edit `buyer_agent_mcp/config.json`:

```json
{
  "buyer_id": "buyer-techcorp",
  "buyer_name": "TechCorp Inc",
  "gam_advertiser_id": "5970944288",
  "gam_trafficker_id": "54879767",
  "trafficker_info": {
    "email": "your.email@gmail.com",
    "user_id": "54879767",
    "name": "Your Name"
  },
  "contact_email": "ads@yourcompany.com",
  "default_settings": {
    "currency": "USD",
    "timezone": "America/New_York",
    "preferred_pricing_model": "CPM"
  }
}
```

Replace with your real IDs from step 3.

### 5. Configure Claude Desktop (3 minutes)

**macOS:** Edit `~/Library/Application Support/Claude/claude_desktop_config.json`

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

**Important:** Adjust paths if your installation directory is different.

### 6. Restart Claude Desktop (1 minute)

1. Quit Claude Desktop completely (Cmd+Q)
2. Reopen Claude Desktop
3. Wait for MCP servers to initialize (~10 seconds)

### 7. Verify Installation (1 minute)

In Claude Desktop, ask:

```
List all available MCP tools
```

You should see **17 tools** total:
- 8 GAM tools (gam_*)
- 3 Seller tools (seller_*)
- 4 Buyer tools (buyer_*)
- 2 Other tools

If you see all these tools, you're ready to go! 🎉

## Your First Campaign (2 minutes)

Ask Claude Desktop:

```
I want to run a $1,000 display campaign targeting US desktop users in the technology category.

1. Use buyer_get_identity to show my buyer info
2. Use seller_get_products to show available products
3. Create an RFP using buyer_create_rfp
4. Submit it to the seller using seller_submit_rfp
5. Review the proposal using buyer_review_proposal
6. Accept it using buyer_accept_proposal
7. Create the order in GAM using seller_create_order
```

Claude will walk through all 7 steps and create a real order in your GAM account!

## Verify in GAM

1. Log into Google Ad Manager
2. Go to **Delivery → Orders**
3. Look for orders with **"AdCP Order"** prefix
4. Click to view line items and targeting

You should see:
- Order created for your advertiser
- Line items with creative placeholders
- Targeting configured (geography, device, ad units)
- Status: DRAFT (ready for approval and creatives)

## What You Just Did

1. ✅ Created a **buyer agent** with your advertiser identity
2. ✅ Queried the **seller's product catalog**
3. ✅ Generated an **RFP** (Request for Proposal) following AdCP protocol
4. ✅ Received a **proposal** with pricing and inventory
5. ✅ Accepted the proposal and created an **Order** message
6. ✅ Seller created a **real GAM order** with line items
7. ✅ Verified the order in GAM UI

All of this happened through **AI agent communication** using the **AdCP protocol** - no manual order creation, no spreadsheets, no email chains!

## Next Steps

### Customize Your Setup

**Edit Buyer Identity:**
```bash
nano buyer_agent_mcp/config.json
```

**Edit Product Catalog:**
```bash
nano seller_agent_mcp/ad_products.json
```

**Map to Your Ad Units:**
1. Get ad unit IDs from GAM
2. Update `gam_ad_unit_id` in product catalog
3. Restart Claude Desktop

### Run More Campaigns

Try different scenarios:
- Video campaigns
- Multi-format campaigns
- Different geographies and targeting
- Various budget levels

### Explore the Tools

**Query GAM directly:**
```
Use gam_get_orders to show me all orders for my advertiser
Use gam_get_line_items for order ID 12345
```

**Check inventory:**
```
Use gam_get_inventory to show me all ad units
```

**Manage advertisers:**
```
Use gam_get_advertisers to list all advertisers
Use gam_create_advertiser to create a new test advertiser
```

## Troubleshooting

### Tools Not Showing Up

**Check logs:**
```
~/Library/Logs/Claude/mcp*.log
```

**Test server manually:**
```bash
cd gam_mcp_server
python server.py
```

Should see: "Starting GAM MCP Server..."

### Authentication Errors

**Verify credentials:**
```bash
cat googleads.yaml
```

**Test GAM connection:**
```bash
python -c "from googleads import ad_manager; client = ad_manager.AdManagerClient.LoadFromStorage('googleads.yaml'); print('Connected!')"
```

### Order Creation Fails

**Verify advertiser ID is real:**
```
Use gam_get_advertisers and find your advertiser
```

**Check buyer config:**
```bash
python -c "import json; print(json.load(open('buyer_agent_mcp/config.json'))['gam_advertiser_id'])"
```

Should output a number, not "YOUR_ADVERTISER_ID_HERE"

## Documentation

- **[README.md](README.md)** - Project overview and features
- **[SETUP.md](SETUP.md)** - Detailed setup with troubleshooting
- **[ARCHITECTURE.md](ARCHITECTURE.md)** - System design and architecture
- **[CLAUDE_DESKTOP_SETUP.md](CLAUDE_DESKTOP_SETUP.md)** - Configuration and testing guide

## Get Help

If you're stuck:

1. Check **SETUP.md** for detailed instructions
2. Review **Claude Desktop logs** for errors
3. Verify all configuration files have correct values
4. Test each MCP server individually

## System Architecture

```
User → Claude Desktop
         ↓
    ┌────┴────┐
    │   MCP   │
    └────┬────┘
         │
    ┌────┴────────────────────┐
    │                         │
    ↓                         ↓
Buyer Agent             Seller Agent
(Identity)              (Products)
    │                         │
    │    AdCP Protocol        │
    └───────→ RFP ───────────→│
    ←──────── Proposal ←──────┘
    └───────→ Order ──────────→│
                                ↓
                          GAM MCP Server
                          (Pure API)
                                ↓
                       Google Ad Manager
```

**Key Principle:** Buyer never touches GAM directly - only communicates via AdCP protocol with Seller, who creates orders.

---

**Questions?** See the detailed documentation or review the example workflow above.

**Ready for production?** Customize the buyer config and product catalog to match your real use case!
