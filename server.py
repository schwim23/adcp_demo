#!/usr/bin/env python3
"""
Google Ad Manager MCP Server
Provides tools for interacting with Google Ad Manager API
"""

import os
import json
import logging
from typing import Any, Optional
from pathlib import Path
from mcp.server.fastmcp import FastMCP
from googleads import ad_manager
from dotenv import load_dotenv
from seller_agent import get_seller_agent
from adcp_protocol import (
    RequestForProposal,
    Order,
    MessageStatus,
)
from gam_integration import create_gam_order_from_adcp

# Load environment variables from .env file
load_dotenv()

# Store proposals in memory (in production, use a database)
_proposal_cache = {}

# Configure logging to stderr (not stdout - that would break MCP communication)
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[logging.StreamHandler()]  # Logs to stderr by default
)
logger = logging.getLogger(__name__)

# Initialize MCP server
mcp = FastMCP("google-ad-manager")

# Google Ad Manager API configuration
NETWORK_CODE = os.getenv("GAM_NETWORK_CODE", "")
API_VERSION = os.getenv("GAM_API_VERSION", "v202502")

# Path to googleads.yaml
GOOGLEADS_YAML_PATH = str(Path(__file__).parent / "googleads.yaml")

# Initialize GAM client
def get_gam_client():
    """Get an initialized Google Ad Manager client."""
    try:
        client = ad_manager.AdManagerClient.LoadFromStorage(GOOGLEADS_YAML_PATH)
        return client
    except Exception as e:
        logger.error(f"Failed to initialize GAM client: {e}")
        return None


@mcp.tool()
async def get_inventory(network_code: str = "") -> str:
    """
    Retrieve ad inventory units from Google Ad Manager.

    Args:
        network_code: GAM network code (uses env var if not provided)

    Returns:
        JSON string with inventory units
    """
    network_code = network_code or NETWORK_CODE

    if not network_code:
        return json.dumps({
            "error": "Network code not provided. Set GAM_NETWORK_CODE env var or pass as parameter."
        })

    try:
        logger.info(f"Fetching inventory for network: {network_code}")

        # Get GAM client
        client = get_gam_client()
        if not client:
            return json.dumps({"error": "Failed to initialize GAM client"})

        # Get InventoryService
        inventory_service = client.GetService('InventoryService', version=API_VERSION)

        # Create statement to get ad units
        statement = ad_manager.StatementBuilder(version=API_VERSION)
        statement = statement.Limit(100)  # Get first 100 ad units

        # Fetch ad units
        response = inventory_service.getAdUnitsByStatement(statement.ToStatement())

        inventory_units = []
        if hasattr(response, 'results') and response.results:
            for ad_unit in response.results:
                # Get sizes
                sizes = []
                if hasattr(ad_unit, 'adUnitSizes') and ad_unit.adUnitSizes:
                    for size_info in ad_unit.adUnitSizes:
                        if hasattr(size_info, 'size') and size_info.size:
                            size = size_info.size
                            sizes.append(f"{size.width}x{size.height}")

                inventory_units.append({
                    "id": ad_unit.id,
                    "name": ad_unit.name,
                    "ad_unit_code": ad_unit.adUnitCode if hasattr(ad_unit, 'adUnitCode') else None,
                    "status": ad_unit.status if hasattr(ad_unit, 'status') else None,
                    "sizes": sizes,
                    "description": ad_unit.description if hasattr(ad_unit, 'description') else None,
                })

        result = {
            "network_code": network_code,
            "total_results": response.totalResultSetSize if hasattr(response, 'totalResultSetSize') else 0,
            "inventory_units": inventory_units,
            "note": "Real data from Google Ad Manager API"
        }

        return json.dumps(result, indent=2)

    except Exception as e:
        logger.error(f"Error fetching inventory: {e}", exc_info=True)
        return json.dumps({"error": str(e)})


@mcp.tool()
async def get_orders(network_code: str = "", advertiser_id: str = "") -> str:
    """
    Retrieve orders from Google Ad Manager.

    Args:
        network_code: GAM network code (uses env var if not provided)
        advertiser_id: Optional filter by advertiser ID

    Returns:
        JSON string with orders
    """
    network_code = network_code or NETWORK_CODE

    if not network_code:
        return json.dumps({
            "error": "Network code not provided. Set GAM_NETWORK_CODE env var or pass as parameter."
        })

    try:
        logger.info(f"Fetching orders for network: {network_code}")

        # Get GAM client
        client = get_gam_client()
        if not client:
            return json.dumps({"error": "Failed to initialize GAM client"})

        # Get OrderService
        order_service = client.GetService('OrderService', version=API_VERSION)

        # Create statement to get orders
        statement = ad_manager.StatementBuilder(version=API_VERSION)

        # Add filter for advertiser if provided
        if advertiser_id:
            statement = statement.Where('advertiserId = :advertiserId')
            statement.WithBindVariable('advertiserId', int(advertiser_id))

        statement = statement.Limit(100)  # Get first 100 orders

        # Fetch orders
        response = order_service.getOrdersByStatement(statement.ToStatement())

        orders = []
        if hasattr(response, 'results') and response.results:
            for order in response.results:
                orders.append({
                    "id": order.id,
                    "name": order.name,
                    "advertiser_id": order.advertiserId if hasattr(order, 'advertiserId') else None,
                    "status": order.status if hasattr(order, 'status') else None,
                    "start_date": str(order.startDateTime.date) if hasattr(order, 'startDateTime') and order.startDateTime else None,
                    "end_date": str(order.endDateTime.date) if hasattr(order, 'endDateTime') and order.endDateTime else None,
                })

        result = {
            "network_code": network_code,
            "total_results": response.totalResultSetSize if hasattr(response, 'totalResultSetSize') else 0,
            "orders": orders,
            "note": "Real data from Google Ad Manager API"
        }

        return json.dumps(result, indent=2)

    except Exception as e:
        logger.error(f"Error fetching orders: {e}", exc_info=True)
        return json.dumps({"error": str(e)})


@mcp.tool()
async def get_line_items(network_code: str = "", order_id: str = "") -> str:
    """
    Retrieve line items from Google Ad Manager.

    Args:
        network_code: GAM network code (uses env var if not provided)
        order_id: Optional filter by order ID

    Returns:
        JSON string with line items
    """
    network_code = network_code or NETWORK_CODE

    if not network_code:
        return json.dumps({
            "error": "Network code not provided. Set GAM_NETWORK_CODE env var or pass as parameter."
        })

    try:
        logger.info(f"Fetching line items for network: {network_code}")

        # Get GAM client
        client = get_gam_client()
        if not client:
            return json.dumps({"error": "Failed to initialize GAM client"})

        # Get LineItemService
        line_item_service = client.GetService('LineItemService', version=API_VERSION)

        # Create statement to get line items
        statement = ad_manager.StatementBuilder(version=API_VERSION)

        # Add filter for order if provided
        if order_id:
            statement = statement.Where('orderId = :orderId')
            statement.WithBindVariable('orderId', int(order_id))

        statement = statement.Limit(100)  # Get first 100 line items

        # Fetch line items
        response = line_item_service.getLineItemsByStatement(statement.ToStatement())

        line_items = []
        if hasattr(response, 'results') and response.results:
            for line_item in response.results:
                line_items.append({
                    "id": line_item.id,
                    "name": line_item.name,
                    "order_id": line_item.orderId if hasattr(line_item, 'orderId') else None,
                    "status": line_item.status if hasattr(line_item, 'status') else None,
                    "cost_type": line_item.costType if hasattr(line_item, 'costType') else None,
                    "cost_per_unit": str(line_item.costPerUnit) if hasattr(line_item, 'costPerUnit') and line_item.costPerUnit else None,
                    "start_date": str(line_item.startDateTime.date) if hasattr(line_item, 'startDateTime') and line_item.startDateTime else None,
                    "end_date": str(line_item.endDateTime.date) if hasattr(line_item, 'endDateTime') and line_item.endDateTime else None,
                })

        result = {
            "network_code": network_code,
            "total_results": response.totalResultSetSize if hasattr(response, 'totalResultSetSize') else 0,
            "line_items": line_items,
            "note": "Real data from Google Ad Manager API"
        }

        return json.dumps(result, indent=2)

    except Exception as e:
        logger.error(f"Error fetching line items: {e}", exc_info=True)
        return json.dumps({"error": str(e)})


@mcp.tool()
async def create_proposal(
    network_code: str = "",
    advertiser_id: str = "",
    name: str = "",
    budget: float = 0.0
) -> str:
    """
    Create a new proposal in Google Ad Manager.

    Args:
        network_code: GAM network code (uses env var if not provided)
        advertiser_id: Advertiser ID for the proposal
        name: Proposal name
        budget: Proposed budget

    Returns:
        JSON string with created proposal details
    """
    network_code = network_code or NETWORK_CODE

    if not network_code:
        return json.dumps({
            "error": "Network code not provided. Set GAM_NETWORK_CODE env var or pass as parameter."
        })

    if not all([advertiser_id, name, budget]):
        return json.dumps({
            "error": "Missing required fields: advertiser_id, name, and budget are required"
        })

    try:
        logger.info(f"Creating proposal: {name} for advertiser: {advertiser_id}")

        result = {
            "network_code": network_code,
            "proposal": {
                "id": "PROP_123456",
                "name": name,
                "advertiser_id": advertiser_id,
                "budget": budget,
                "status": "DRAFT",
                "created_at": "2024-01-03T22:30:00Z"
            },
            "note": "This is mock data. Real GAM API integration coming next."
        }

        return json.dumps(result, indent=2)

    except Exception as e:
        logger.error(f"Error creating proposal: {e}")
        return json.dumps({"error": str(e)})


@mcp.resource("config://gam/network")
async def get_network_config() -> str:
    """
    Get current GAM network configuration.

    Returns:
        JSON string with network configuration
    """
    config = {
        "network_code": NETWORK_CODE or "NOT_SET",
        "api_version": API_VERSION,
        "status": "connected" if NETWORK_CODE else "not_configured"
    }

    return json.dumps(config, indent=2)


# ========================================
# AdCP Seller Agent Tools
# ========================================

@mcp.tool()
async def get_advertisers() -> str:
    """
    Get list of advertisers (companies) from Google Ad Manager.

    Returns:
        JSON string with advertiser list
    """
    try:
        logger.info("Fetching advertisers from GAM")

        # Get GAM client
        client = get_gam_client()
        if not client:
            return json.dumps({"error": "Failed to initialize GAM client"})

        company_service = client.GetService('CompanyService', version=API_VERSION)

        # Get all advertisers
        statement = (ad_manager.StatementBuilder(version=API_VERSION)
                    .Where('type = :type')
                    .WithBindVariable('type', 'ADVERTISER')
                    .Limit(100))

        response = company_service.getCompaniesByStatement(statement.ToStatement())

        advertisers = []
        if hasattr(response, 'results') and response.results:
            for company in response.results:
                advertisers.append({
                    "id": company.id,
                    "name": company.name,
                    "type": company.type,
                    "comment": company.comment if hasattr(company, 'comment') else None
                })

        result = {
            "network_code": NETWORK_CODE,
            "total_advertisers": len(advertisers),
            "advertisers": advertisers
        }

        return json.dumps(result, indent=2)

    except Exception as e:
        logger.error(f"Error fetching advertisers: {e}", exc_info=True)
        return json.dumps({"error": str(e)})


@mcp.tool()
async def get_ad_products() -> str:
    """
    Get available ad products from the seller's catalog.

    Returns:
        JSON string with available ad products
    """
    try:
        logger.info("Fetching ad products catalog")
        seller = get_seller_agent()

        result = {
            "seller_id": seller.seller_id,
            "seller_name": seller.seller_name,
            "total_products": len(seller.ad_products),
            "products": seller.ad_products
        }

        return json.dumps(result, indent=2)

    except Exception as e:
        logger.error(f"Error fetching ad products: {e}", exc_info=True)
        return json.dumps({"error": str(e)})


@mcp.tool()
async def submit_rfp(rfp_json: str) -> str:
    """
    Submit a Request for Proposal (RFP) to the seller agent.

    The seller will respond with a proposal containing matching ad products.

    Args:
        rfp_json: JSON string of the RFP (RequestForProposal schema)

    Returns:
        JSON string with the proposal response

    Example RFP:
        {
            "rfp_id": "RFP-2026-001",
            "buyer_id": "buyer-acme",
            "campaign_name": "Spring Campaign",
            "requirements": {
                "format": "display",
                "sizes": [{"width": 728, "height": 90}],
                "targeting": {
                    "geography": ["US"],
                    "device_types": ["desktop"],
                    "content_categories": ["news"]
                },
                "budget_usd": 5000.0,
                "start_date": "2026-03-01",
                "end_date": "2026-03-31",
                "preferred_pricing_model": "CPM"
            }
        }
    """
    try:
        logger.info("Processing RFP submission")

        # Parse RFP JSON
        rfp_dict = json.loads(rfp_json)
        rfp = RequestForProposal(**rfp_dict)

        # Get seller agent and process RFP
        seller = get_seller_agent()
        proposal = seller.process_rfp(rfp)

        # Cache the proposal for later order creation
        proposal_dict = proposal.model_dump()
        _proposal_cache[proposal.proposal_id] = {
            'proposal': proposal_dict,
            'rfp': rfp_dict
        }
        logger.info(f"Cached proposal {proposal.proposal_id}")

        # Return proposal as JSON
        return json.dumps(proposal_dict, indent=2)

    except json.JSONDecodeError as e:
        logger.error(f"Invalid JSON in RFP: {e}")
        return json.dumps({"error": f"Invalid JSON: {str(e)}"})
    except Exception as e:
        logger.error(f"Error processing RFP: {e}", exc_info=True)
        return json.dumps({"error": str(e)})


@mcp.tool()
async def accept_proposal_and_create_order(
    proposal_id: str,
    buyer_id: str,
    buyer_name: str,
    order_json: str,
    advertiser_id: str = ""
) -> str:
    """
    Accept a proposal and create an order in Google Ad Manager.

    This will:
    1. Validate the order against the proposal
    2. Use existing advertiser or create new one
    3. Create an order in GAM
    4. Create line items in GAM
    5. Return an order confirmation

    Args:
        proposal_id: ID of the accepted proposal
        buyer_id: Buyer identifier
        buyer_name: Buyer name
        order_json: JSON string of the order details
        advertiser_id: Optional GAM advertiser ID to use (if not provided, will create/find one)

    Returns:
        JSON string with order confirmation including GAM order details

    Example Order:
        {
            "order_id": "ORD-2026-001",
            "proposal_id": "PROP-ABC123",
            "buyer_id": "buyer-acme",
            "buyer_name": "ACME Corp",
            "line_items": [
                {
                    "proposal_line_item_id": "LI-XYZ789",
                    "accepted": true
                }
            ],
            "total_price_usd": 5000.0
        }
    """
    try:
        logger.info(f"Processing order for proposal {proposal_id}")

        # Parse order JSON
        order_dict = json.loads(order_json)
        order = Order(**order_dict)

        # Get GAM client
        client = get_gam_client()
        if not client:
            return json.dumps({"error": "Failed to initialize GAM client"})

        # Get cached proposal
        if proposal_id not in _proposal_cache:
            return json.dumps({
                "error": f"Proposal {proposal_id} not found. Please submit RFP first to generate proposal."
            })

        cached_data = _proposal_cache[proposal_id]
        proposal_data = cached_data['proposal']

        # Get ad products catalog
        seller = get_seller_agent()
        ad_products = seller.ad_products

        # Create actual order and line items in GAM
        logger.info(f"Creating real GAM order for proposal {proposal_id}")

        try:
            # Convert advertiser_id to int if provided
            adv_id = int(advertiser_id) if advertiser_id else None

            gam_details_dict = create_gam_order_from_adcp(
                client=client,
                network_code=NETWORK_CODE,
                api_version=API_VERSION,
                order_data=order_dict,
                proposal_data=proposal_data,
                ad_products=ad_products,
                advertiser_id=adv_id
            )

            # Create confirmation with real GAM details
            confirmation = seller.create_order_confirmation(
                order=order,
                gam_order_id=gam_details_dict['gam_order_id'],
                gam_line_item_ids=gam_details_dict['gam_line_item_ids']
            )

            # Add advertiser info to confirmation
            result = confirmation.model_dump()
            result['gam_details']['advertiser_id'] = gam_details_dict['advertiser_id']

            logger.info(f"Successfully created GAM order {gam_details_dict['gam_order_id']} with {len(gam_details_dict['gam_line_item_ids'])} line items")

            return json.dumps(result, indent=2)

        except Exception as gam_error:
            logger.error(f"Failed to create GAM order: {gam_error}", exc_info=True)
            return json.dumps({
                "error": f"Failed to create GAM order: {str(gam_error)}",
                "proposal_id": proposal_id,
                "order_id": order.order_id
            })

    except json.JSONDecodeError as e:
        logger.error(f"Invalid JSON in order: {e}")
        return json.dumps({"error": f"Invalid JSON: {str(e)}"})
    except Exception as e:
        logger.error(f"Error processing order: {e}", exc_info=True)
        return json.dumps({"error": str(e)})


def main():
    """Run the MCP server."""
    logger.info("Starting Google Ad Manager MCP Server...")
    logger.info(f"Network Code: {NETWORK_CODE or 'NOT SET'}")
    logger.info(f"API Version: {API_VERSION}")

    # Run with stdio transport (for local Claude Desktop connection)
    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()
