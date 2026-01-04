# AdCP System Architecture

## Overview

The system is refactored into **three independent, modular components** that work together to enable agentic AI ad buying.

```
┌─────────────────┐
│  Buyer Agent    │ ← Has identity, creates campaigns
└────────┬────────┘
         │ AdCP Protocol (RFP)
         ▼
┌─────────────────┐
│  Seller Agent   │ ← Manages products, creates proposals
└────────┬────────┘
         │ GAM API Calls
         ▼
┌─────────────────┐
│ GAM MCP Server  │ ← Pure GAM API interface
└─────────────────┘
         │
         ▼
    Google Ad Manager
```

---

## Module 1: GAM MCP Server

**Purpose**: Pure API interface to Google Ad Manager

**Location**: `/gam_mcp_server/`

### Responsibilities
- ✅ Provide MCP tools for all GAM operations
- ✅ Handle authentication and API connections
- ✅ Return raw GAM data with no business logic
- ✅ Be usable by ANY agent or LLM

### Tools Provided
```python
# Inventory
gam_get_inventory()

# Companies/Advertisers
gam_get_advertisers()
gam_create_advertiser(name, comment)

# Orders
gam_get_orders(advertiser_id?)
gam_create_order(name, advertiser_id, trafficker_id, dates...)

# Line Items
gam_get_line_items(order_id?)
gam_create_line_item(name, order_id, targeting...)

# Users
gam_get_users()
```

### Key Files
- `server.py` - MCP server implementation
- `README.md` - Usage documentation

### Configuration
- Uses `googleads.yaml` in project root
- Reads from `.env` for network code
- Runs as standalone MCP server

---

## Module 2: Seller Agent

**Purpose**: Ad seller business logic and proposal management

**Location**: `/seller_agent/`

### Responsibilities
- ✅ Maintain ad product catalog
- ✅ Process RFPs from buyers
- ✅ Generate proposals with pricing
- ✅ Create orders in GAM (via GAM MCP Server)
- ✅ Manage seller configuration

### Components

#### `agent.py` - Seller Agent Core
```python
class SellerAgent:
    def process_rfp(rfp) → Proposal
    def create_order_in_gam(proposal, order) → GAMOrderDetails
    def get_ad_products() → List[Product]
```

#### `ad_products.json` - Product Catalog
```json
{
  "products": [
    {
      "product_id": "adcp-video-001",
      "gam_ad_unit_id": "23332428432",
      "pricing": {...},
      "targeting": {...}
    }
  ]
}
```

#### `config.json` - Seller Configuration
```json
{
  "seller_id": "seller-gam-demo",
  "seller_name": "GAM AdCP Demo Seller",
  "network_code": "10236567",
  "default_trafficker_id": "XXXXXX"
}
```

### How It Works
1. Receives RFP (AdCP protocol message)
2. Matches products to requirements
3. Generates proposal with pricing
4. When order accepted:
   - Calls `gam_create_order()` via MCP
   - Calls `gam_create_line_item()` for each line item
   - Returns order confirmation

---

## Module 3: Buyer Agent

**Purpose**: Ad buyer identity and campaign creation

**Location**: `/buyer_agent/`

### Responsibilities
- ✅ Represent a specific buyer/advertiser
- ✅ Create campaign briefs
- ✅ Generate RFPs
- ✅ Review proposals
- ✅ Accept orders

### Components

#### `agent.py` - Buyer Agent Core
```python
class BuyerAgent:
    def create_rfp(campaign_brief) → RFP
    def review_proposal(proposal) → Decision
    def accept_proposal(proposal) → Order
```

#### `config.json` - Buyer Identity
```json
{
  "buyer_id": "buyer-techcorp",
  "buyer_name": "TechCorp Inc",
  "gam_advertiser_id": "5887041927",
  "contact_email": "ads@techcorp.com",
  "default_budget_range": {
    "min": 1000,
    "max": 50000
  }
}
```

#### `campaign_brief.py` - Campaign Templates
```python
class CampaignBrief:
    budget: float
    target_audience: Targeting
    objectives: List[str]

    def to_rfp() → RFP
```

### How It Works
1. Configured with buyer identity (including GAM advertiser ID)
2. Creates campaign brief from user input
3. Generates RFP and sends to seller
4. Reviews proposal
5. Sends order with **correct advertiser ID**

---

## Shared Components

**Location**: `/` (project root)

### `adcp_protocol.py`
Protocol message schemas shared by all agents:
- `RequestForProposal`
- `ProposalResponse`
- `Order`
- `OrderConfirmation`

### `googleads.yaml`
GAM API credentials (used by GAM MCP Server)

### `.env`
Environment configuration

---

## Communication Flow

### End-to-End Workflow

```
1. User → Buyer Agent
   "I want to run a $5,000 display campaign"

2. Buyer Agent → Seller Agent (via AdCP)
   RFP {
     buyer_id: "buyer-techcorp",
     requirements: {...}
   }

3. Seller Agent → Seller Agent
   - Loads ad_products.json
   - Matches products
   - Generates proposal

4. Seller Agent → Buyer Agent (via AdCP)
   Proposal {
     line_items: [...],
     total_price: $4,250
   }

5. User reviews proposal → Buyer Agent
   "Accept this proposal"

6. Buyer Agent → Seller Agent (via AdCP)
   Order {
     buyer_id: "buyer-techcorp",
     advertiser_id: 5887041927,  ← Buyer's GAM advertiser ID!
     line_items: [...]
   }

7. Seller Agent → GAM MCP Server
   gam_create_order(
     name="AdCP Order ORD-001",
     advertiser_id=5887041927,    ← Uses buyer's advertiser ID
     trafficker_id=...,
     ...
   )

8. GAM MCP Server → Google Ad Manager
   Creates real order

9. Seller Agent → Buyer Agent
   OrderConfirmation {
     gam_order_id: "12345",
     status: "CONFIRMED"
   }
```

---

## Key Improvements

### ✅ Separation of Concerns
- **GAM MCP Server**: Pure API, no business logic
- **Seller Agent**: Business logic, no direct API calls
- **Buyer Agent**: Identity and campaign management

### ✅ Configurable Identity
- Buyer agent has config with **real GAM advertiser ID**
- No more trying to create advertisers on the fly
- Works with existing GAM setup

### ✅ Reusable Components
- GAM MCP Server can be used by any agent
- AdCP protocol is shared and extensible
- Each agent can run independently

### ✅ Clear Responsibilities
- Buyer knows who they are (identity)
- Seller knows products and pricing
- GAM MCP just executes API calls

---

## Migration from Old Structure

### What Moved Where

| Old File | New Location | Changes |
|----------|--------------|---------|
| `server.py` | `gam_mcp_server/server.py` | Removed business logic, pure GAM tools |
| `seller_agent.py` | `seller_agent/agent.py` | Now uses GAM MCP tools |
| `ad_products.json` | `seller_agent/ad_products.json` | Moved to seller module |
| `gam_integration.py` | ❌ Removed | Replaced by GAM MCP tools |
| `adcp_protocol.py` | `adcp_protocol.py` (root) | Shared by all agents |

### New Files

| File | Purpose |
|------|---------|
| `seller_agent/config.json` | Seller configuration |
| `buyer_agent/agent.py` | Buyer agent implementation |
| `buyer_agent/config.json` | Buyer identity and GAM advertiser ID |
| `ARCHITECTURE.md` | This file |

---

## Testing the New Architecture

### 1. Start GAM MCP Server
```bash
cd gam_mcp_server
source ../venv/bin/activate
python server.py
```

### 2. Configure Buyer Agent
Edit `buyer_agent/config.json`:
```json
{
  "buyer_id": "buyer-techcorp",
  "buyer_name": "TechCorp Inc",
  "gam_advertiser_id": "YOUR_REAL_ADVERTISER_ID"
}
```

### 3. Run End-to-End Test
```python
# Buyer creates RFP
buyer = BuyerAgent(config)
rfp = buyer.create_rfp(campaign_brief)

# Seller processes RFP
seller = SellerAgent()
proposal = seller.process_rfp(rfp)

# Buyer accepts
order = buyer.accept_proposal(proposal)

# Seller creates in GAM
gam_details = seller.create_order_in_gam(proposal, order)
```

---

## Next Steps

1. ✅ GAM MCP Server implemented
2. 🔄 Seller Agent refactoring (in progress)
3. ⏳ Buyer Agent creation
4. ⏳ Update Claude Desktop config
5. ⏳ End-to-end testing

---

**Status**: Architecture defined, GAM MCP Server complete, Seller Agent in progress
