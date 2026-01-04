#!/usr/bin/env python3
"""
Buyer Agent MCP Server

Represents a specific advertiser/buyer in the AdCP ecosystem.
Creates RFPs, reviews proposals, accepts orders.
Never directly interacts with GAM - only communicates via AdCP protocol.
"""

import os
import json
import logging
import uuid
from pathlib import Path
from datetime import datetime

from mcp.server.fastmcp import FastMCP
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[logging.StreamHandler()]
)
logger = logging.getLogger(__name__)

# Initialize MCP server
mcp = FastMCP("buyer-agent")

# Load buyer configuration
CONFIG_FILE = Path(__file__).parent / "config.json"


def load_config() -> dict:
    """Load buyer configuration."""
    try:
        with open(CONFIG_FILE, 'r') as f:
            return json.load(f)
    except Exception as e:
        logger.error(f"Failed to load config: {e}")
        return {}


BUYER_CONFIG = load_config()


# ========================================
# Identity Tools
# ========================================

@mcp.tool()
async def buyer_get_identity() -> str:
    """
    Get buyer identity and configuration.

    Returns:
        JSON string with buyer details
    """
    try:
        logger.info("Fetching buyer identity")
        return json.dumps(BUYER_CONFIG, indent=2)

    except Exception as e:
        logger.error(f"Error fetching identity: {e}", exc_info=True)
        return json.dumps({"error": str(e)})


# ========================================
# Campaign & RFP Tools
# ========================================

@mcp.tool()
async def buyer_create_rfp(
    campaign_name: str,
    format: str,
    sizes_json: str,
    geography_json: str,
    device_types_json: str,
    content_categories_json: str,
    budget_usd: float,
    impressions_goal: int,
    start_date: str,
    end_date: str,
    notes: str = ""
) -> str:
    """
    Create a Request for Proposal (RFP) to send to sellers.

    Args:
        campaign_name: Name of the campaign
        format: Ad format (display, video, native, audio)
        sizes_json: JSON array of sizes [{"width": 728, "height": 90}, ...]
        geography_json: JSON array of country codes ["US", "CA", ...]
        device_types_json: JSON array of device types ["desktop", "mobile", "tablet"]
        content_categories_json: JSON array of categories ["technology", "news", ...]
        budget_usd: Total campaign budget in USD
        impressions_goal: Desired number of impressions
        start_date: Campaign start date (YYYY-MM-DD)
        end_date: Campaign end date (YYYY-MM-DD)
        notes: Optional additional notes

    Returns:
        JSON string of RequestForProposal (AdCP protocol)

    Example:
        campaign_name="Spring 2026 Launch"
        format="display"
        sizes_json='[{"width": 728, "height": 90}, {"width": 300, "height": 250}]'
        geography_json='["US", "CA"]'
        device_types_json='["desktop", "mobile"]'
        content_categories_json='["technology", "business"]'
        budget_usd=5000.0
        impressions_goal=500000
        start_date="2026-03-01"
        end_date="2026-03-31"
    """
    try:
        logger.info(f"Creating RFP for campaign: {campaign_name}")

        # Parse JSON inputs
        sizes = json.loads(sizes_json)
        geography = json.loads(geography_json)
        device_types = json.loads(device_types_json)
        content_categories = json.loads(content_categories_json)

        # Generate RFP ID
        rfp_id = f"RFP-{datetime.utcnow().strftime('%Y%m%d')}-{uuid.uuid4().hex[:6].upper()}"

        # Create RFP according to AdCP protocol
        rfp = {
            "message_type": "request_for_proposal",
            "rfp_id": rfp_id,
            "buyer_id": BUYER_CONFIG['buyer_id'],
            "buyer_name": BUYER_CONFIG['buyer_name'],
            "campaign_name": campaign_name,
            "requirements": {
                "format": format,
                "sizes": sizes,
                "targeting": {
                    "geography": geography,
                    "device_types": device_types,
                    "content_categories": content_categories
                },
                "budget_usd": budget_usd,
                "impressions_goal": impressions_goal,
                "start_date": start_date,
                "end_date": end_date,
                "preferred_pricing_model": BUYER_CONFIG['default_settings']['preferred_pricing_model']
            },
            "additional_notes": notes,
            "timestamp": datetime.utcnow().isoformat()
        }

        logger.info(f"Created RFP {rfp_id}")
        return json.dumps(rfp, indent=2)

    except Exception as e:
        logger.error(f"Error creating RFP: {e}", exc_info=True)
        return json.dumps({"error": str(e)})


# ========================================
# Proposal Review Tools
# ========================================

@mcp.tool()
async def buyer_review_proposal(proposal_json: str) -> str:
    """
    Review a proposal from a seller.

    Analyzes the proposal and provides a review summary including:
    - Whether it meets requirements
    - Price comparison to budget
    - Recommendations

    Args:
        proposal_json: JSON string of ProposalResponse (from seller)

    Returns:
        JSON string with review analysis
    """
    try:
        logger.info("Reviewing proposal")
        proposal = json.loads(proposal_json)

        # Extract key details
        total_price = proposal.get('total_price_usd', 0)
        line_items = proposal.get('line_items', [])
        seller_name = proposal.get('seller_name', 'Unknown')

        # Calculate total impressions
        total_impressions = sum(item.get('quantity', 0) for item in line_items)

        # Analyze
        review = {
            "proposal_id": proposal.get('proposal_id'),
            "seller": seller_name,
            "analysis": {
                "total_cost": total_price,
                "total_impressions": total_impressions,
                "effective_cpm": round((total_price / total_impressions * 1000), 2) if total_impressions > 0 else 0,
                "line_items_count": len(line_items)
            },
            "products_offered": [
                {
                    "name": item['product']['product_name'],
                    "format": item['product']['format'],
                    "rate_cpm": item['product']['rate_usd'],
                    "impressions": item['quantity'],
                    "cost": item['total_price_usd']
                }
                for item in line_items
            ],
            "recommendation": "Review recommended" if total_price > 0 else "No matching inventory",
            "buyer_action_required": "Use buyer_accept_proposal to accept this proposal"
        }

        return json.dumps(review, indent=2)

    except Exception as e:
        logger.error(f"Error reviewing proposal: {e}", exc_info=True)
        return json.dumps({"error": str(e)})


# ========================================
# Order Acceptance Tools
# ========================================

@mcp.tool()
async def buyer_accept_proposal(
    proposal_id: str,
    proposal_json: str,
    accept_all: bool = True
) -> str:
    """
    Accept a proposal and create an Order to send to the seller.

    Args:
        proposal_id: ID of the proposal being accepted
        proposal_json: JSON string of the original proposal
        accept_all: Whether to accept all line items (default: true)

    Returns:
        JSON string of Order (AdCP protocol) to send to seller

    Note: After creating the order, you must send it to the seller via
    seller_create_order() with this buyer's GAM advertiser ID.
    """
    try:
        logger.info(f"Accepting proposal {proposal_id}")
        proposal = json.loads(proposal_json)

        # Generate order ID
        order_id = f"ORD-{datetime.utcnow().strftime('%Y%m%d')}-{uuid.uuid4().hex[:6].upper()}"

        # Create order line items
        line_items = []
        for prop_line_item in proposal.get('line_items', []):
            line_items.append({
                "proposal_line_item_id": prop_line_item['line_item_id'],
                "accepted": accept_all,
                "notes": None
            })

        # Create order according to AdCP protocol
        order = {
            "message_type": "order",
            "order_id": order_id,
            "proposal_id": proposal_id,
            "buyer_id": BUYER_CONFIG['buyer_id'],
            "buyer_name": BUYER_CONFIG['buyer_name'],
            "gam_advertiser_id": BUYER_CONFIG['gam_advertiser_id'],
            "gam_trafficker_id": BUYER_CONFIG.get('gam_trafficker_id', ''),
            "line_items": line_items,
            "total_price_usd": proposal.get('total_price_usd', 0),
            "payment_terms": "Net 30",
            "notes": f"Order acceptance for proposal {proposal_id}",
            "timestamp": datetime.utcnow().isoformat()
        }

        logger.info(f"Created order {order_id}")

        return json.dumps({
            "order": order,
            "next_step": {
                "action": "Send this order to seller",
                "tool": "seller_create_order",
                "parameters": {
                    "proposal_id": proposal_id,
                    "order_json": json.dumps(order),
                    "advertiser_id": BUYER_CONFIG['gam_advertiser_id'],
                    "trafficker_id": BUYER_CONFIG.get('gam_trafficker_id', '')
                }
            }
        }, indent=2)

    except Exception as e:
        logger.error(f"Error accepting proposal: {e}", exc_info=True)
        return json.dumps({"error": str(e)})


def main():
    """Run the Buyer Agent MCP server."""
    logger.info("Starting Buyer Agent MCP Server...")
    logger.info(f"Buyer: {BUYER_CONFIG.get('buyer_name', 'Unknown')} ({BUYER_CONFIG.get('buyer_id', 'Unknown')})")
    logger.info(f"GAM Advertiser ID: {BUYER_CONFIG.get('gam_advertiser_id', 'NOT SET')}")
    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()
