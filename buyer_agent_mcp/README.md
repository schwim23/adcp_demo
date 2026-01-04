# Buyer Agent MCP Server

Represents a specific advertiser/buyer in the AdCP ecosystem.

## Configuration

1. Copy the example config:
   ```bash
   cp config.json.example config.json
   ```

2. Edit `config.json` with your details:
   - `gam_advertiser_id`: Your GAM advertiser ID (find in GAM UI under Admin → Companies)
   - `gam_trafficker_id`: Your GAM user ID (find using `gam_get_users` tool)
   - Update contact email and trafficker info

3. Never commit `config.json` to Git (it's in .gitignore)

## Tools Provided

- `buyer_get_identity` - Get buyer configuration
- `buyer_create_rfp` - Create Request for Proposal
- `buyer_review_proposal` - Review seller's proposal
- `buyer_accept_proposal` - Accept proposal and generate order

## Usage

The buyer agent never directly calls GAM APIs. It only:
1. Creates RFPs following AdCP protocol
2. Reviews proposals from sellers
3. Accepts proposals to create Orders

The seller agent handles all GAM integration.
