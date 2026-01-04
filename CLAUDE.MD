# Project Context: GAM MCP Server for AdCP Protocol Demo

## Project Overview

This project is building an **end-to-end demo of agentic AI ad buying** using the **AdCP (Ad Commerce Protocol)**. The goal is to demonstrate how AI agents can facilitate programmatic advertising transactions between buyers and sellers.

## Architecture

```
Claude Desktop (Buyer Agent)
       ↓
   MCP Protocol
       ↓
GAM MCP Server (This Project)
       ↓
Google Ad Manager API
       ↓
Publisher's Ad Inventory
```

## Project Goals

### Phase 1: GAM MCP Server (Current)
- [x] Create MCP server project structure
- [ ] Set up Google Ad Manager API authentication
- [ ] Implement core GAM tools:
  - `get_inventory`: Retrieve available ad units
  - `get_orders`: View current orders
  - `get_line_items`: View line items
  - `create_proposal`: Create new ad proposals
- [ ] Test with Claude Desktop locally

### Phase 2: Demo Ad Products
- [ ] Save demo ad products that map to GAM inventory
- [ ] Create ad product catalog with:
  - Ad unit sizes (728x90, 300x250, etc.)
  - Pricing (CPM rates)
  - Targeting options
  - Availability

### Phase 3: Seller Agent
- [ ] Build seller agent that:
  - Listens for ad buy requests
  - Checks GAM inventory availability
  - Negotiates pricing
  - Creates orders in GAM
  - Returns confirmation to buyer

### Phase 4: AdCP Protocol Integration
- [ ] Implement AdCP protocol messages:
  - Request for Proposal (RFP)
  - Proposal Response
  - Order Confirmation
  - Campaign Reporting
- [ ] Add AdCP message validation
- [ ] Implement AdCP workflow state machine

### Phase 5: Development Workflow
- [ ] Initialize Git repository
- [ ] Push to GitHub
- [ ] Set up CI/CD pipeline
- [ ] Configure automatic updates from codex

## Google Ad Manager Account

- **Account Owner**: Mike Schwimmer
- **Network Code**: (To be configured)
- **Access Level**: Publisher/Admin

## Technical Stack

- **Language**: Python 3.x
- **MCP Framework**: FastMCP (official Python SDK)
- **API Client**: Google Ads Python library (googleads)
- **Authentication**: OAuth 2.0 or Service Account
- **Transport**: stdio (for local Claude Desktop connection)

## Key Files

- `server.py`: Main MCP server implementation
- `requirements.txt`: Python dependencies
- `.env`: Environment variables (not committed to Git)
- `README.md`: Project documentation
- `CLAUDE.MD`: This file - project context for Claude

## Authentication Requirements

### Google Ad Manager API Setup
1. Google Cloud Console project
2. Enable Ad Manager API
3. Create OAuth 2.0 credentials OR service account
4. Get refresh token or service account key
5. Configure network code from GAM account

### Environment Variables Needed
```bash
GAM_NETWORK_CODE=your_network_code
GAM_CLIENT_ID=your_client_id
GAM_CLIENT_SECRET=your_client_secret
GAM_REFRESH_TOKEN=your_refresh_token
```

## MCP Tools Exposed

### Tools (Actions)
1. **get_inventory**: List available ad units
2. **get_orders**: List current orders
3. **get_line_items**: List line items for orders
4. **create_proposal**: Create new ad proposal

### Resources (Read-only data)
1. **config://gam/network**: Network configuration

## Testing Strategy

1. **Local Testing**: Use MCP Inspector
   ```bash
   npx @modelcontextprotocol/inspector python server.py
   ```

2. **Claude Desktop Testing**: Configure in `claude_desktop_config.json`
   ```json
   {
     "mcpServers": {
       "google-ad-manager": {
         "command": "python",
         "args": ["/Users/mikeschwimmer/adcp_demo/server.py"]
       }
     }
   }
   ```

3. **Integration Testing**: Test full buyer-seller workflow

## Next Steps

1. Set up virtual environment and install dependencies
2. Configure Google Ad Manager API credentials
3. Implement real API calls (currently using mock data)
4. Test with Claude Desktop
5. Build seller agent logic
6. Implement AdCP protocol

## References

- [MCP Documentation](https://modelcontextprotocol.io/)
- [Google Ad Manager API](https://developers.google.com/ad-manager)
- [AdCP Protocol Specification](https://adcp.org/) (if available)
- [FastMCP Documentation](https://github.com/modelcontextprotocol/python-sdk)

## Notes

- Currently using **mock data** for all API responses
- Need to obtain GAM Network Code from account
- Need to set up Google Cloud project for API access
- Server runs on **stdio transport** for local Claude Desktop connection
- All logs go to **stderr** to avoid corrupting MCP JSON-RPC messages

## Current Implementation Status

### ✅ Phase 1: GAM MCP Server (COMPLETE)
- Real GAM API integration working
- Tools: get_inventory, get_orders, get_line_items
- Tested with real data from network 10236567

### ✅ Phase 2: Demo Ad Products (COMPLETE)
- Created ad_products.json with 4 products
- Mapped to real GAM inventory (adcp_video, adcp_display_homepage)
- Pricing: $5-$15 CPM
- Multiple targeting options

### ✅ Phase 3: Seller Agent (COMPLETE)
- Built seller_agent.py with full RFP processing
- Automatic proposal generation
- Product matching algorithm
- Order confirmation workflow

### ✅ Phase 4: AdCP Protocol (COMPLETE)
- Implemented adcp_protocol.py with all message types:
  - RequestForProposal (RFP)
  - ProposalResponse
  - Order
  - OrderConfirmation
  - CampaignReport
- Full Pydantic validation
- Protocol documentation

### 🔄 Phase 5: Development Workflow (PENDING)
- Initialize Git repository
- Push to GitHub
- Set up CI/CD pipeline

## New MCP Tools

### AdCP Workflow Tools
1. **get_ad_products** - View seller's ad product catalog
2. **submit_rfp** - Submit RFP and receive proposal
3. **accept_proposal_and_create_order** - Accept proposal and create GAM order

### GAM Management Tools
4. **get_inventory** - Retrieve GAM ad units
5. **get_orders** - Retrieve GAM orders
6. **get_line_items** - Retrieve GAM line items
7. **create_proposal** - Legacy GAM proposal creation

## Testing the Demo

See ADCP_DEMO_GUIDE.md for complete walkthrough.

Quick test:
1. "What ad products are available?"
2. "I want to run a $5000 display campaign targeting US desktop users"
3. "Accept the proposal and create the order"

---

Last Updated: 2026-01-03
Project Status: Phase 2-4 Complete - Ready for Testing
