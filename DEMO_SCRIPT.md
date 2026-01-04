# AdCP Protocol Demo Script
## End-to-End Agentic AI Ad Buying Workflow

This guide provides a complete walkthrough of the AdCP (Ad Commerce Protocol) demo, showcasing how AI agents automate programmatic advertising transactions.

---

## 🎬 Demo Overview

**What You'll Demonstrate:**
- AI-powered ad buying between buyer and seller agents
- Automated RFP generation and proposal matching
- Real-time order creation in Google Ad Manager
- Complete AdCP protocol workflow

**Time Required:** 5-10 minutes

**Prerequisites:**
- Claude Desktop running with GAM MCP server connected
- Google Ad Manager account (Network: 10236567)

---

## 📋 Demo Script

### Part 1: Discovery - View Available Inventory (2 min)

#### Step 1A: Check Seller's Ad Products

**You say to Claude:**
```
What ad products are available from the seller?
```

**What Claude will show:**
- 4 ad products with complete details
- Product IDs, names, formats (display/video)
- Pricing: $5.00 - $15.00 CPM
- Available sizes and targeting options

**Key Points to Highlight:**
- ✨ These products are automatically generated from your real GAM inventory
- ✨ Each product maps to actual ad units (adcp_video, adcp_display_homepage)
- ✨ Pricing and targeting are pre-configured for easy buying

#### Step 1B (Optional): View Raw GAM Inventory

**You say to Claude:**
```
Show me the raw GAM inventory
```

**What Claude will show:**
- Direct feed from Google Ad Manager API
- All 23 ad units in your network
- Including the AdCP-specific units

**Key Point:**
- ✨ The seller agent intelligently packages raw inventory into buyer-friendly products

---

### Part 2: Request for Proposal (RFP) - Buyer Initiates (3 min)

#### Step 2: Submit Campaign Requirements

**You say to Claude:**
```
I'm the marketing director at TechCorp and I want to launch a new product campaign.

Campaign Details:
- Product: AI-powered project management tool
- Budget: $5,000
- Target Audience: US professionals on desktop computers
- Content Categories: Technology and Business
- Ad Sizes: 728x90 leaderboard and 300x250 medium rectangle
- Campaign Duration: March 1-31, 2026
- Goal: 500,000 impressions

Please submit an RFP to the seller for this campaign.
```

**What Claude will do:**
1. Extract requirements from your natural language
2. Structure it into an AdCP-compliant RFP message
3. Call the `submit_rfp` tool
4. Receive a proposal back from the seller agent

**What you'll see:**
```json
{
  "proposal_id": "PROP-XXXXXXXX",
  "rfp_id": "RFP-2026-001",
  "seller_name": "GAM AdCP Demo Seller",
  "line_items": [
    {
      "line_item_id": "LI-XXXXXXXX",
      "product": {
        "product_id": "adcp-display-homepage-001",
        "product_name": "ADCP Display Homepage Premium",
        "rate_usd": 8.50,
        "estimated_impressions": 500000
      },
      "quantity": 500000,
      "total_price_usd": 4250.00
    }
  ],
  "total_price_usd": 4250.00,
  "valid_until": "2026-01-10T..."
}
```

**Key Points to Highlight:**
- ✨ **Natural Language Processing**: Claude understood your plain English requirements
- ✨ **Intelligent Matching**: Seller agent automatically found the best matching products
- ✨ **Instant Pricing**: Real-time proposal with exact costs and impressions
- ✨ **Budget Optimization**: Proposal came in under budget ($4,250 vs $5,000)

---

### Part 3: Review and Accept Proposal (2 min)

#### Step 3A: Review the Proposal

**You say to Claude:**
```
Can you explain this proposal in simple terms?
```

**What Claude will explain:**
- Which product was matched (Premium Display Homepage)
- Why it was selected (matches your requirements)
- Breakdown of costs ($8.50 CPM × 500,000 impressions)
- Expected delivery dates

#### Step 3B: Accept and Create Order

**You say to Claude:**
```
This looks great! I'd like to accept this proposal.
Buyer info:
- Company: TechCorp Inc
- Buyer ID: buyer-techcorp-2026

Please create the order.
```

**What Claude will do:**
1. Format the acceptance into an AdCP Order message
2. Call `accept_proposal_and_create_order` tool
3. Create a record in Google Ad Manager (demo mode)
4. Return order confirmation

**What you'll see:**
```json
{
  "confirmation_id": "CONF-XXXXXXXX",
  "order_id": "ORD-2026-001",
  "status": "accepted",
  "message": "Order confirmed and created in Google Ad Manager",
  "gam_details": {
    "gam_order_id": "GAM-ORD-2026-001",
    "gam_order_name": "AdCP Order ORD-2026-001",
    "gam_line_item_ids": ["GAM-LI-0"],
    "network_code": "10236567"
  }
}
```

**Key Points to Highlight:**
- ✨ **Instant Order Creation**: From proposal to confirmed order in seconds
- ✨ **GAM Integration**: Order details are recorded in your ad server
- ✨ **Full Transparency**: Complete order confirmation with GAM IDs
- ✨ **Ready to Deliver**: Campaign can start immediately on March 1st

---

### Part 4: Verification (Optional - 2 min)

#### Step 4: Verify in GAM (if implementing real order creation)

**You say to Claude:**
```
Show me my recent GAM orders
```

**What Claude will show:**
- All orders in your GAM account
- Including the newly created AdCP order (if implemented)

---

## 🎯 Alternative Demo Scenarios

### Scenario 2: Video Campaign

**You say:**
```
I need to run a video ad campaign for our brand awareness initiative.

Campaign Details:
- Budget: $3,000
- Target: US mobile users
- Video length: 15-30 seconds
- Content: Entertainment and News categories
- Duration: April 1-30, 2026

Submit an RFP for this.
```

**Expected Match:** ADCP Video products (Standard or Premium)

### Scenario 3: Budget-Constrained Campaign

**You say:**
```
I have a limited budget campaign:
- Budget: $500
- Target: US desktop users
- Any standard display sizes work
- Duration: 1 week in March

What can you offer?
```

**Expected Match:** ADCP Display Homepage Standard ($5 CPM) - the most cost-effective option

### Scenario 4: Multi-Format Campaign

**You say:**
```
I want a comprehensive campaign with both display and video ads:
- Total Budget: $10,000
- Split evenly between display and video
- Target: US and Canada, all devices
- Duration: Q1 2026 (Jan-Mar)

Submit separate RFPs for display and video.
```

**Expected:** Two proposals, one for each format

---

## 🎤 Talking Points for Your Demo

### Opening (30 seconds)
*"Today I'm going to show you how AI agents can completely automate the ad buying process using the AdCP protocol. Instead of weeks of back-and-forth emails, negotiations, and manual order creation, we'll execute a complete transaction in minutes."*

### During Product Discovery (30 seconds)
*"The seller agent has packaged their raw GAM inventory into buyer-friendly products with clear pricing and targeting. Notice how each product is mapped to real ad units in Google Ad Manager."*

### During RFP Submission (1 minute)
*"Watch how I can describe my campaign in plain English, and Claude will automatically structure it into a standardized RFP. The seller agent then intelligently matches my requirements to available inventory and generates a proposal instantly. No human intervention needed."*

### During Order Acceptance (1 minute)
*"With one command, the order is accepted, formatted according to the AdCP protocol, and created in Google Ad Manager. The entire process—from initial request to confirmed order—took less than 5 minutes. In traditional ad buying, this would take days or weeks."*

### Closing (30 seconds)
*"This is the future of programmatic advertising: AI agents negotiating and transacting autonomously, with full transparency, real-time pricing, and instant execution. The AdCP protocol provides the standardized messaging layer that makes this possible."*

---

## 🐛 Troubleshooting

### Issue: "No matching products found"

**Possible Causes:**
- RFP requirements too specific (e.g., asking for sizes not in inventory)
- Geography not supported (only US, CA, UK, AU available)

**Solution:**
- Simplify requirements
- Ask Claude: "What targeting options are available?"

### Issue: "Failed to initialize GAM client"

**Possible Causes:**
- Authentication token expired
- Network connection issue

**Solution:**
- Restart Claude Desktop
- Check ~/Library/Logs/Claude/mcp*.log for details

### Issue: Tool not found

**Possible Causes:**
- MCP server not connected
- Claude Desktop needs restart

**Solution:**
- Check for hammer icon 🔨 in Claude Desktop
- Restart Claude Desktop completely

---

## 📊 Demo Success Metrics

After your demo, you should have shown:

- ✅ 4 ad products available from seller catalog
- ✅ Automated RFP generation from natural language
- ✅ Intelligent product matching by seller agent
- ✅ Real-time proposal with exact pricing
- ✅ One-command order acceptance
- ✅ Order confirmation with GAM details
- ✅ Complete AdCP protocol workflow (RFP → Proposal → Order → Confirmation)

---

## 🚀 Advanced Demo Features (If Time Permits)

### Show the Raw Protocol Messages

**You say:**
```
Can you show me the raw AdCP protocol message for that RFP?
```

**What it demonstrates:**
- Standardized message format
- JSON structure with full validation
- How the protocol enables interoperability

### Compare Multiple Proposals

**You say:**
```
Submit RFPs to get proposals for both Premium and Standard display products
```

**What it demonstrates:**
- Seller can offer multiple options
- Buyer can compare proposals
- Flexibility in the protocol

### Show Error Handling

**You say:**
```
Submit an RFP for ad sizes that don't exist: 999x999
```

**What it demonstrates:**
- Graceful error handling
- Clear error messages
- Protocol robustness

---

## 📝 Demo Checklist

**Before Starting:**
- [ ] Claude Desktop is running
- [ ] GAM MCP server is connected (check for 🔨 icon)
- [ ] You've tested "What ad products are available?" and got 4 products
- [ ] You have this demo script open

**During Demo:**
- [ ] Show product catalog
- [ ] Submit RFP with natural language
- [ ] Explain the proposal response
- [ ] Accept and create order
- [ ] Show order confirmation

**After Demo:**
- [ ] Answer questions about implementation
- [ ] Discuss potential use cases
- [ ] Share CLAUDE.MD for technical details

---

## 🎓 Technical Deep-Dive (For Technical Audiences)

If your audience is technical, you can also show:

1. **Protocol Schemas** (`adcp_protocol.py`)
   - Show the Pydantic models
   - Explain validation and type safety

2. **Seller Agent Logic** (`seller_agent.py`)
   - Show product matching algorithm
   - Explain proposal generation

3. **MCP Integration** (`server.py`)
   - Show tool definitions
   - Explain how Claude Desktop connects

4. **Real GAM Integration**
   - Show actual inventory from GAM API
   - Explain v202502 API version

---

## 💡 Tips for a Great Demo

1. **Go Slow**: Pause after each step to let the audience absorb
2. **Narrate**: Explain what's happening even if it seems obvious
3. **Show, Don't Tell**: Let Claude do the work, don't just describe it
4. **Handle Errors Gracefully**: If something fails, explain why and retry
5. **Engage**: Ask the audience what campaign they'd like to see
6. **Customize**: Use real company names or scenarios relevant to your audience

---

## 📚 Next Steps After Demo

Direct your audience to:
- **CLAUDE.MD** - Full project context and architecture
- **ADCP_DEMO_GUIDE.MD** - Detailed technical guide
- **GitHub Repository** - (Once you push the code)
- **adcp_protocol.py** - Protocol specification

---

**Questions? Issues? Check the logs:**
```bash
tail -f ~/Library/Logs/Claude/mcp-server-google-ad-manager.log
```

**Good luck with your demo! 🚀**
