#!/usr/bin/env python3
"""
Seller Agent MCP Server

Handles ad products, proposals, and order creation in GAM.
Communicates with buyers via AdCP protocol.
"""

import os
import json
import logging
import uuid
from pathlib import Path
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional

from mcp.server.fastmcp import FastMCP
from googleads import ad_manager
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
mcp = FastMCP("seller-agent")

# Configuration
SELLER_ID = "seller-gam-demo"
SELLER_NAME = "GAM AdCP Demo Seller"
NETWORK_CODE = os.getenv("GAM_NETWORK_CODE", "")
API_VERSION = os.getenv("GAM_API_VERSION", "v202502")
GOOGLEADS_YAML_PATH = str(Path(__file__).parent.parent / "googleads.yaml")

# In-memory storage (in production, use database)
_proposal_cache = {}


def get_gam_client():
    """Get GAM API client."""
    try:
        client = ad_manager.AdManagerClient.LoadFromStorage(GOOGLEADS_YAML_PATH)
        return client
    except Exception as e:
        logger.error(f"Failed to initialize GAM client: {e}")
        return None


def load_ad_products() -> List[Dict]:
    """Load ad products from catalog."""
    try:
        products_file = Path(__file__).parent / "ad_products.json"
        with open(products_file, 'r') as f:
            catalog = json.load(f)
            return catalog.get('products', [])
    except Exception as e:
        logger.error(f"Failed to load ad products: {e}")
        return []


# ========================================
# Product Catalog Tools
# ========================================

@mcp.tool()
async def seller_get_products() -> str:
    """
    Get available ad products from seller's catalog.

    Returns:
        JSON string with product catalog
    """
    try:
        logger.info("Fetching ad products")
        products = load_ad_products()

        return json.dumps({
            "seller_id": SELLER_ID,
            "seller_name": SELLER_NAME,
            "network_code": NETWORK_CODE,
            "total_products": len(products),
            "products": products
        }, indent=2)

    except Exception as e:
        logger.error(f"Error fetching products: {e}", exc_info=True)
        return json.dumps({"error": str(e)})


# ========================================
# RFP Processing Tools
# ========================================

@mcp.tool()
async def seller_submit_rfp(rfp_json: str) -> str:
    """
    Submit RFP to seller and receive proposal.

    Args:
        rfp_json: JSON string of RequestForProposal

    Returns:
        JSON string of ProposalResponse

    Example RFP:
    {
        "rfp_id": "RFP-001",
        "buyer_id": "buyer-techcorp",
        "campaign_name": "Spring Campaign",
        "requirements": {
            "format": "display",
            "sizes": [{"width": 728, "height": 90}],
            "targeting": {
                "geography": ["US"],
                "device_types": ["desktop"],
                "content_categories": ["technology"]
            },
            "budget_usd": 5000.0,
            "impressions_goal": 500000,
            "start_date": "2026-03-01",
            "end_date": "2026-03-31",
            "preferred_pricing_model": "CPM"
        }
    }
    """
    try:
        logger.info("Processing RFP")
        rfp = json.loads(rfp_json)

        # Load products and match to requirements
        products = load_ad_products()
        requirements = rfp['requirements']

        matching_products = []
        for product in products:
            # Match format
            if product['format'] != requirements['format']:
                continue

            # Match sizes
            product_sizes = {(s['width'], s['height']) for s in product['sizes']}
            required_sizes = {(s['width'], s['height']) for s in requirements['sizes']}
            if not product_sizes.intersection(required_sizes):
                continue

            # Match geography
            if requirements.get('targeting', {}).get('geography'):
                product_geo = set(product['targeting']['geography'])
                required_geo = set(requirements['targeting']['geography'])
                if not product_geo.intersection(required_geo):
                    continue

            matching_products.append(product)

        # Generate proposal
        proposal_id = f"PROP-{uuid.uuid4().hex[:8].upper()}"
        line_items = []

        impressions_per_product = requirements.get('impressions_goal', 0) // max(len(matching_products), 1)

        for product in matching_products:
            product_sizes = {(s['width'], s['height']): s for s in product['sizes']}
            required_sizes = {(s['width'], s['height']): s for s in requirements['sizes']}
            matching_size_tuples = set(product_sizes.keys()).intersection(set(required_sizes.keys()))

            sizes = [
                {"width": w, "height": h, "name": product_sizes[(w, h)].get('name')}
                for w, h in matching_size_tuples
            ]

            quantity = impressions_per_product if impressions_per_product else int((requirements['budget_usd'] / len(matching_products)) * 1000 / product['pricing']['rate_usd'])
            rate = product['pricing']['rate_usd']
            total_price = (quantity / 1000) * rate

            line_items.append({
                "line_item_id": f"LI-{uuid.uuid4().hex[:8].upper()}",
                "product": {
                    "product_id": product['product_id'],
                    "product_name": product['product_name'],
                    "format": product['format'],
                    "sizes": sizes,
                    "pricing_model": product['pricing']['model'],
                    "rate_usd": rate,
                    "estimated_impressions": quantity,
                    "description": product['description'],
                    "gam_ad_unit_id": product['gam_ad_unit_id']
                },
                "quantity": quantity,
                "unit_price_usd": rate,
                "total_price_usd": round(total_price, 2),
                "targeting": requirements.get('targeting', {}),
                "start_date": requirements['start_date'],
                "end_date": requirements['end_date']
            })

        proposal = {
            "message_type": "proposal",
            "proposal_id": proposal_id,
            "rfp_id": rfp['rfp_id'],
            "seller_id": SELLER_ID,
            "seller_name": SELLER_NAME,
            "line_items": line_items,
            "total_price_usd": round(sum(item['total_price_usd'] for item in line_items), 2),
            "notes": f"Proposal for {rfp['campaign_name']}. Includes {len(line_items)} line item(s).",
            "valid_until": (datetime.utcnow() + timedelta(days=7)).isoformat(),
            "timestamp": datetime.utcnow().isoformat()
        }

        # Cache proposal for order creation
        _proposal_cache[proposal_id] = {
            'proposal': proposal,
            'rfp': rfp
        }

        logger.info(f"Generated proposal {proposal_id} with {len(line_items)} line items")
        return json.dumps(proposal, indent=2)

    except Exception as e:
        logger.error(f"Error processing RFP: {e}", exc_info=True)
        return json.dumps({"error": str(e)})


# ========================================
# Order Creation Tools
# ========================================

@mcp.tool()
async def seller_create_order(
    proposal_id: str,
    order_json: str,
    advertiser_id: str,
    trafficker_id: str = ""
) -> str:
    """
    Create order in GAM from accepted proposal.

    Args:
        proposal_id: ID of the proposal being accepted
        order_json: JSON string of Order (AdCP protocol)
        advertiser_id: GAM advertiser ID to use
        trafficker_id: Optional GAM user/trafficker ID (will auto-detect if not provided)

    Returns:
        JSON string of OrderConfirmation

    Example Order:
    {
        "order_id": "ORD-001",
        "proposal_id": "PROP-ABC123",
        "buyer_id": "buyer-techcorp",
        "buyer_name": "TechCorp Inc",
        "line_items": [
            {"proposal_line_item_id": "LI-XYZ", "accepted": true}
        ],
        "total_price_usd": 5000.0
    }
    """
    try:
        logger.info(f"Creating order for proposal {proposal_id}")

        # Get cached proposal
        if proposal_id not in _proposal_cache:
            return json.dumps({"error": f"Proposal {proposal_id} not found"})

        cached = _proposal_cache[proposal_id]
        proposal = cached['proposal']
        order = json.loads(order_json)

        # Get GAM client
        client = get_gam_client()
        if not client:
            return json.dumps({"error": "Failed to initialize GAM client"})

        # Get trafficker ID - priority order:
        # 1. From order JSON (buyer's configured trafficker)
        # 2. From function parameter
        # 3. Auto-detect from active users
        if not trafficker_id:
            # Try to get from order
            trafficker_id = order.get('gam_trafficker_id', '')

        if not trafficker_id:
            # Auto-detect from active users
            logger.info("No trafficker ID provided, auto-detecting from active users")
            user_service = client.GetService('UserService', version=API_VERSION)
            statement = (ad_manager.StatementBuilder(version=API_VERSION)
                        .Where('isActive = :isActive')
                        .WithBindVariable('isActive', True)
                        .Limit(1))
            response = user_service.getUsersByStatement(statement.ToStatement())
            if hasattr(response, 'results') and response.results:
                trafficker_id = str(response.results[0].id)
            else:
                return json.dumps({"error": "No active users found for trafficker"})

        logger.info(f"Using trafficker ID: {trafficker_id}")

        # Create order
        order_service = client.GetService('OrderService', version=API_VERSION)
        first_line_item = proposal['line_items'][0]
        start_date = first_line_item['start_date']
        end_date = first_line_item['end_date']

        from datetime import datetime as dt
        start_dt = dt.strptime(start_date, '%Y-%m-%d')
        end_dt = dt.strptime(end_date, '%Y-%m-%d')

        gam_order = {
            'name': f"AdCP Order {order['order_id']}",
            'advertiserId': int(advertiser_id),
            'traffickerId': int(trafficker_id),
            'startDateTime': {
                'date': {'year': start_dt.year, 'month': start_dt.month, 'day': start_dt.day},
                'hour': 0, 'minute': 0, 'second': 0, 'timeZoneId': 'America/New_York'
            },
            'endDateTime': {
                'date': {'year': end_dt.year, 'month': end_dt.month, 'day': end_dt.day},
                'hour': 23, 'minute': 59, 'second': 59, 'timeZoneId': 'America/New_York'
            },
            'notes': f"AdCP Order\nProposal: {proposal_id}\nBuyer: {order['buyer_name']}"
        }

        created_orders = order_service.createOrders([gam_order])
        gam_order_id = created_orders[0].id

        logger.info(f"Created GAM order {gam_order_id}")

        # Create line items
        line_item_service = client.GetService('LineItemService', version=API_VERSION)
        gam_line_item_ids = []

        for prop_line_item in proposal['line_items']:
            product = prop_line_item['product']

            creative_placeholders = [
                {'size': {'width': s['width'], 'height': s['height'], 'isAspectRatio': False}}
                for s in product['sizes']
            ]

            targeting = {
                'inventoryTargeting': {
                    'targetedAdUnits': [{
                        'adUnitId': product['gam_ad_unit_id'],
                        'includeDescendants': True
                    }]
                }
            }

            # Add geography targeting
            geography = prop_line_item['targeting'].get('geography', [])
            if geography:
                country_map = {'US': 2840, 'CA': 2124, 'UK': 2826, 'GB': 2826, 'AU': 2036}
                geo_targeting = [
                    {'id': country_map[code], 'displayName': code}
                    for code in geography if code in country_map
                ]
                if geo_targeting:
                    targeting['geoTargeting'] = {'targetedLocations': geo_targeting}

            cost_per_unit_micros = int(product['rate_usd'] * 1000000)

            gam_line_item = {
                'name': f"{gam_order['name']} - {product['product_name']}",
                'orderId': gam_order_id,
                'startDateTime': gam_order['startDateTime'],
                'endDateTime': gam_order['endDateTime'],
                'lineItemType': 'STANDARD',
                'costType': 'CPM',
                'costPerUnit': {'currencyCode': 'USD', 'microAmount': cost_per_unit_micros},
                'primaryGoal': {
                    'goalType': 'LIFETIME',
                    'unitType': 'IMPRESSIONS',
                    'units': prop_line_item['quantity']
                },
                'targeting': targeting,
                'creativeRotationType': 'OPTIMIZED',
                'creativePlaceholders': creative_placeholders,
                'environmentType': 'BROWSER',
                'companionDeliveryOption': 'OPTIONAL',
                'allowOverbook': True
            }

            created_line_items = line_item_service.createLineItems([gam_line_item])
            gam_line_item_ids.append(str(created_line_items[0].id))

        logger.info(f"Created {len(gam_line_item_ids)} line items")

        # Create confirmation
        confirmation = {
            "message_type": "order_confirmation",
            "confirmation_id": f"CONF-{uuid.uuid4().hex[:8].upper()}",
            "order_id": order['order_id'],
            "status": "accepted",
            "gam_details": {
                "gam_order_id": str(gam_order_id),
                "gam_order_name": gam_order['name'],
                "gam_line_item_ids": gam_line_item_ids,
                "network_code": NETWORK_CODE,
                "advertiser_id": advertiser_id
            },
            "message": "Order confirmed and created in Google Ad Manager",
            "timestamp": datetime.utcnow().isoformat()
        }

        return json.dumps(confirmation, indent=2)

    except Exception as e:
        logger.error(f"Error creating order: {e}", exc_info=True)
        return json.dumps({"error": str(e)})


def main():
    """Run the Seller Agent MCP server."""
    logger.info("Starting Seller Agent MCP Server...")
    logger.info(f"Seller: {SELLER_NAME} ({SELLER_ID})")
    logger.info(f"Network Code: {NETWORK_CODE}")
    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()
