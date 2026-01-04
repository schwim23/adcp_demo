# AdCP Protocol Demo Guide

## Overview

This guide demonstrates an end-to-end agentic AI ad buying workflow using the AdCP (Ad Commerce Protocol). The demo showcases how AI agents can automate programmatic advertising transactions between buyers and sellers.

## Architecture

```
Buyer Agent (Claude Desktop)
       ↓
   [1] Submit RFP
       ↓
Seller Agent (GAM MCP Server)
       ↓
   [2] Generate Proposal
       ↓
Buyer Agent Reviews & Accepts
       ↓
   [3] Create Order
       ↓
Seller Agent Creates in GAM
       ↓
   [4] Order Confirmation
```

## Available Tools

### Seller-Side Tools

1. **get_ad_products** - View available ad inventory
2. **submit_rfp** - Submit Request for Proposal
3. **accept_proposal_and_create_order** - Accept proposal and create GAM order

### GAM Management Tools

4. **get_inventory** - View GAM ad units
5. **get_orders** - View GAM orders
6. **get_line_items** - View GAM line items
7. **create_proposal** - Legacy GAM proposal creation

## Demo Walkthrough

### Step 1: View Available Ad Products

Ask Claude:
```
What ad products are available from the seller?
```

You should see 4 products:
- ADCP Video Premium ($15 CPM)
- ADCP Video Standard ($10 CPM)
- ADCP Display Homepage Premium ($8.50 CPM)
- ADCP Display Homepage Standard ($5 CPM)

### Step 2: Submit an RFP

Ask Claude to create an RFP for a campaign. For example:
```
I want to run a display ad campaign for my tech product launch.
Budget: $5,000
Target: US audience on desktop
Sizes: 728x90 leaderboard and 300x250 medium rectangle
Dates: March 1-31, 2026
Please submit an RFP to the seller.
```

Claude will:
1. Format the RFP using the AdCP protocol
2. Submit it via the `submit_rfp` tool
3. Receive a proposal back with matching products

### Step 3: Review the Proposal

The seller will respond with:
- Matching ad products
- Line items with pricing
- Total cost
- Estimated impressions

Example proposal structure:
```json
{
  "proposal_id": "PROP-ABC123",
  "line_items": [
    {
      "product": {
        "product_name": "ADCP Display Homepage Premium",
        "rate_usd": 8.50
      },
      "quantity": 500000,
      "total_price_usd": 4250.00
    }
  ],
  "total_price_usd": 4250.00
}
```

### Step 4: Accept the Proposal

If you want to accept, ask Claude:
```
I'd like to accept this proposal. Please create the order.
```

Claude will:
1. Format the order using the AdCP protocol
2. Call `accept_proposal_and_create_order`
3. Receive order confirmation with GAM order IDs

### Step 5: Verify in GAM (Optional)

You can verify the order was recorded:
```
Show me my recent GAM orders
```

## Example Conversation Flow

### Full Example

```
User: What ad products does the seller have available?