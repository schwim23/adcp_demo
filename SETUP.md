# AdCP Demo System Setup Guide

Complete setup guide for the GAM AdCP Demo System with three independent MCP servers.

## Table of Contents

1. [Prerequisites](#prerequisites)
2. [Installation](#installation)
3. [GAM API Configuration](#gam-api-configuration)
4. [Buyer Configuration](#buyer-configuration)
5. [Claude Desktop Configuration](#claude-desktop-configuration)
6. [Testing](#testing)
7. [Troubleshooting](#troubleshooting)

---

## Prerequisites

### Required Accounts

1. **Google Ad Manager Account**
   - Publisher/Admin access level
   - Network code available
   - At least one advertiser created

2. **Google Cloud Console Account**
   - API access enabled
   - OAuth 2.0 credentials created

3. **Claude Desktop**
   - Latest version installed
   - MCP support enabled

### Required Software

- Python 3.8 or higher
- pip package manager
- Git (optional, for version control)

---

## Installation

### 1. Clone or Download Project

```bash
cd /Users/mikeschwimmer
git clone <your-repo-url> adcp_demo
cd adcp_demo
```

Or if you already have the files, just navigate to the directory:

```bash
cd /Users/mikeschwimmer/adcp_demo
```

### 2. Create Virtual Environment

```bash
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### 3. Install Dependencies

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

### 4. Verify Installation

```bash
python -c "import mcp; print('MCP installed successfully')"
python -c "from googleads import ad_manager; print('Google Ads library installed')"
```

---

## GAM API Configuration

### Step 1: Google Cloud Console Setup

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project or select existing one
3. Enable **Google Ad Manager API**
4. Go to **APIs & Services → Credentials**
5. Click **Create Credentials → OAuth 2.0 Client ID**
6. Application type: **Desktop app**
7. Name it: "GAM AdCP Demo"
8. Download credentials JSON

### Step 2: Get OAuth Refresh Token

Run the authentication script:

```bash
source venv/bin/activate
python -c "
from googleads import ad_manager, oauth2

CLIENT_ID = 'your_client_id_here'
CLIENT_SECRET = 'your_client_secret_here'

flow = oauth2.GoogleServiceAccountClient.GetAPIScope('ad_manager')
client = oauth2.GoogleRefreshTokenClient(CLIENT_ID, CLIENT_SECRET, flow)
authorize_url = client.GenerateAuthorizeUrl()
print('Visit this URL:', authorize_url)
code = input('Enter authorization code: ')
client.FetchAccessToken(code)
print('Refresh token:', client.refresh_token)
"
```

### Step 3: Create googleads.yaml

Create `/Users/mikeschwimmer/adcp_demo/googleads.yaml`:

```yaml
ad_manager:
  application_name: GAM-MCP-Server
  network_code: 'YOUR_NETWORK_CODE'
  client_id: YOUR_CLIENT_ID
  client_secret: YOUR_CLIENT_SECRET
  refresh_token: YOUR_REFRESH_TOKEN
```

Replace the placeholders with your actual values.

### Step 4: Create .env File

Create `/Users/mikeschwimmer/adcp_demo/.env`:

```bash
GAM_NETWORK_CODE=YOUR_NETWORK_CODE
GAM_API_VERSION=v202502
GAM_CLIENT_ID=YOUR_CLIENT_ID
GAM_CLIENT_SECRET=YOUR_CLIENT_SECRET
GAM_REFRESH_TOKEN=YOUR_REFRESH_TOKEN
```

### Step 5: Test GAM Connection

```bash
cd gam_mcp_server
python server.py
```

You should see:
```
Starting GAM MCP Server...
Network Code: YOUR_NETWORK_CODE
Server running on stdio...
```

Press Ctrl+C to stop.

---

## Buyer Configuration

### Step 1: Get Your Advertiser ID

You need a real advertiser ID from your GAM account. There are two ways to get this:

#### Option A: Use GAM UI

1. Log into Google Ad Manager
2. Go to **Admin → Companies**
3. Filter by **Type: Advertiser**
4. Click on an advertiser
5. The ID is in the URL: `.../company/detail?companyId=123456789`

#### Option B: Use GAM MCP Server

1. Start the GAM MCP server:
   ```bash
   cd /Users/mikeschwimmer/adcp_demo/gam_mcp_server
   python server.py
   ```

2. In another terminal, use MCP Inspector:
   ```bash
   npx @modelcontextprotocol/inspector python server.py
   ```

3. Call `gam_get_advertisers` tool
4. Copy an advertiser ID from the results

#### Option C: Create New Test Advertiser

Using MCP Inspector:
1. Call `gam_create_advertiser` with:
   - name: "AdCP Demo Buyer"
   - comment: "Test advertiser for AdCP demo"
2. Copy the returned advertiser ID

### Step 2: Update Buyer Config

Edit `/Users/mikeschwimmer/adcp_demo/buyer_agent_mcp/config.json`:

```json
{
  "buyer_id": "buyer-techcorp",
  "buyer_name": "TechCorp Inc",
  "gam_advertiser_id": "123456789",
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

**Important**: Replace `123456789` with your real advertiser ID!

### Step 3: Verify Buyer Config

```bash
cd /Users/mikeschwimmer/adcp_demo/buyer_agent_mcp
python -c "import json; print(json.load(open('config.json'))['gam_advertiser_id'])"
```

Should output your advertiser ID.

---

## Claude Desktop Configuration

### Step 1: Locate Config File

**macOS**: `~/Library/Application Support/Claude/claude_desktop_config.json`

**Windows**: `%APPDATA%\Claude\claude_desktop_config.json`

**Linux**: `~/.config/Claude/claude_desktop_config.json`

### Step 2: Backup Existing Config

```bash
cp ~/Library/Application\ Support/Claude/claude_desktop_config.json ~/Library/Application\ Support/Claude/claude_desktop_config.json.backup
```

### Step 3: Update Config

Edit the file and add all three MCP servers:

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

**Note**: Adjust paths if your installation directory is different.

### Step 4: Restart Claude Desktop

1. Quit Claude Desktop completely (Cmd+Q on Mac)
2. Reopen Claude Desktop
3. Wait for initialization (may take 10-15 seconds)

### Step 5: Verify Installation

In a new Claude conversation, ask:

```
List all available MCP tools
```

You should see tools from all three servers:

**GAM Tools**:
- gam_get_inventory
- gam_get_advertisers
- gam_create_advertiser
- gam_get_orders
- gam_create_order
- gam_get_line_items
- gam_create_line_item
- gam_get_users

**Seller Tools**:
- seller_get_products
- seller_submit_rfp
- seller_create_order

**Buyer Tools**:
- buyer_get_identity
- buyer_create_rfp
- buyer_review_proposal
- buyer_accept_proposal

---

## Testing

### Quick Test

In Claude Desktop, run through this workflow:

```
1. Use buyer_get_identity to show me the buyer configuration

2. Use seller_get_products to list available ad products

3. Create an RFP for a display campaign:
   - Campaign: "Test Campaign"
   - Format: display
   - Sizes: [{"width": 728, "height": 90}]
   - Geography: ["US"]
   - Devices: ["desktop"]
   - Categories: ["technology"]
   - Budget: $1000
   - Impressions: 100000
   - Start: 2026-03-01
   - End: 2026-03-31

4. Submit the RFP to the seller to get a proposal

5. Review the proposal

6. Accept the proposal and create the order in GAM
```

### Detailed Test

See `CLAUDE_DESKTOP_SETUP.md` for comprehensive testing instructions.

### Verify in GAM UI

1. Log into Google Ad Manager
2. Go to **Delivery → Orders**
3. Look for orders with "AdCP Order" prefix
4. Click to view line items
5. Verify targeting and creative placeholders

---

## Troubleshooting

### MCP Servers Not Loading

**Symptom**: Tools don't appear in Claude

**Solutions**:
1. Check Claude Desktop logs: Help → View Logs
2. Verify Python path is correct:
   ```bash
   which python
   /Users/mikeschwimmer/adcp_demo/venv/bin/python
   ```
3. Test servers manually:
   ```bash
   cd /Users/mikeschwimmer/adcp_demo/gam_mcp_server
   python server.py
   ```
4. Check for Python errors in logs

### Authentication Errors

**Symptom**: "Failed to initialize GAM client" errors

**Solutions**:
1. Verify `googleads.yaml` exists in project root
2. Check refresh token is still valid
3. Ensure API is enabled in Google Cloud Console
4. Verify network code is correct

### Config File Errors

**Symptom**: "Failed to load config" in logs

**Solutions**:
1. Verify JSON syntax in config files:
   ```bash
   python -m json.tool buyer_agent_mcp/config.json
   python -m json.tool seller_agent_mcp/ad_products.json
   ```
2. Check file paths are correct
3. Ensure files have read permissions

### Order Creation Fails

**Symptom**: "Advertiser not found" or "UNEXECUTABLE" error

**Solutions**:
1. Verify advertiser ID in buyer config is real (not 123456789 placeholder)
2. Check advertiser exists in your GAM account:
   ```
   Use gam_get_advertisers to list all advertisers
   ```
3. Ensure trafficker ID is valid (auto-detected from active users)

### Proposal Not Found

**Symptom**: "Proposal PROP-XXX not found"

**Solutions**:
1. The seller agent keeps proposals in memory
2. If you restart seller agent, proposals are lost
3. Create a new RFP to generate a fresh proposal
4. Don't restart seller agent between RFP and order creation

### Permission Errors

**Symptom**: Python can't access files or directories

**Solutions**:
1. Check file permissions:
   ```bash
   ls -la /Users/mikeschwimmer/adcp_demo/
   ```
2. Ensure your user owns the files:
   ```bash
   chown -R $(whoami) /Users/mikeschwimmer/adcp_demo/
   ```

### Network/API Errors

**Symptom**: Connection timeouts or API rate limits

**Solutions**:
1. Check internet connection
2. Verify GAM API quota in Google Cloud Console
3. Check GAM service status
4. Wait a few minutes if rate limited

---

## Project Structure

```
adcp_demo/
├── venv/                          # Virtual environment
├── googleads.yaml                 # GAM API credentials
├── .env                           # Environment variables
├── requirements.txt               # Python dependencies
├── SETUP.md                       # This file
├── ARCHITECTURE.md                # System architecture docs
├── CLAUDE_DESKTOP_SETUP.md        # Claude Desktop config guide
├── gam_mcp_server/
│   ├── server.py                  # Pure GAM API MCP server
│   └── README.md                  # GAM server documentation
├── seller_agent_mcp/
│   ├── server.py                  # Seller agent MCP server
│   ├── ad_products.json           # Product catalog
│   └── adcp_protocol.py           # AdCP protocol schemas
└── buyer_agent_mcp/
    ├── server.py                  # Buyer agent MCP server
    ├── config.json                # Buyer configuration
    └── adcp_protocol.py           # AdCP protocol schemas
```

---

## Environment Variables Reference

| Variable | Description | Example |
|----------|-------------|---------|
| GAM_NETWORK_CODE | Your GAM network code | 10236567 |
| GAM_API_VERSION | GAM API version to use | v202502 |
| GAM_CLIENT_ID | OAuth client ID | 405988...apps.googleusercontent.com |
| GAM_CLIENT_SECRET | OAuth client secret | GOCSPX-... |
| GAM_REFRESH_TOKEN | OAuth refresh token | 1//05Xel... |

---

## Security Notes

1. **Never commit** `googleads.yaml` or `.env` to version control
2. **Add to .gitignore**:
   ```
   googleads.yaml
   .env
   *.pyc
   __pycache__/
   venv/
   ```
3. **Rotate credentials** periodically
4. **Limit OAuth scopes** to only what's needed
5. **Use service accounts** for production deployments

---

## Next Steps

After successful setup:

1. ✅ Run test workflow (see Testing section)
2. ✅ Verify orders in GAM UI
3. Customize buyer identity (edit `buyer_agent_mcp/config.json`)
4. Customize products (edit `seller_agent_mcp/ad_products.json`)
5. Map products to your real ad units
6. Run production campaigns
7. Monitor performance in GAM

---

## Getting Help

- **Architecture Questions**: See `ARCHITECTURE.md`
- **Claude Desktop Setup**: See `CLAUDE_DESKTOP_SETUP.md`
- **GAM API Issues**: Check [GAM API Documentation](https://developers.google.com/ad-manager)
- **MCP Issues**: See [MCP Documentation](https://modelcontextprotocol.io/)
- **AdCP Protocol**: See [AdCP Specification](https://github.com/adcontextprotocol/adcp)

---

**Ready to test?** Follow the Testing section above, then refer to `CLAUDE_DESKTOP_SETUP.md` for the complete walkthrough.
