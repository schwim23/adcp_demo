#!/usr/bin/env python3
"""
Google Ad Manager MCP Server

Pure MCP interface to Google Ad Manager API.
Provides low-level tools for GAM operations - no business logic.
"""

import os
import json
import logging
from pathlib import Path
from mcp.server.fastmcp import FastMCP
from googleads import ad_manager
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Configure logging to stderr
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[logging.StreamHandler()]
)
logger = logging.getLogger(__name__)

# Initialize MCP server
mcp = FastMCP("google-ad-manager")

# Configuration
NETWORK_CODE = os.getenv("GAM_NETWORK_CODE", "")
API_VERSION = os.getenv("GAM_API_VERSION", "v202502")
GOOGLEADS_YAML_PATH = str(Path(__file__).parent.parent / "googleads.yaml")


def get_gam_client():
    """Get an initialized Google Ad Manager client."""
    try:
        client = ad_manager.AdManagerClient.LoadFromStorage(GOOGLEADS_YAML_PATH)
        return client
    except Exception as e:
        logger.error(f"Failed to initialize GAM client: {e}")
        return None


# ========================================
# Inventory Tools
# ========================================

@mcp.tool()
async def gam_get_inventory() -> str:
    """
    Get ad inventory units from Google Ad Manager.

    Returns:
        JSON string with inventory units
    """
    try:
        logger.info("Fetching inventory from GAM")
        client = get_gam_client()
        if not client:
            return json.dumps({"error": "Failed to initialize GAM client"})

        inventory_service = client.GetService('InventoryService', version=API_VERSION)
        statement = ad_manager.StatementBuilder(version=API_VERSION).Limit(100)
        response = inventory_service.getAdUnitsByStatement(statement.ToStatement())

        inventory_units = []
        if hasattr(response, 'results') and response.results:
            for ad_unit in response.results:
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

        return json.dumps({
            "network_code": NETWORK_CODE,
            "total_results": response.totalResultSetSize if hasattr(response, 'totalResultSetSize') else 0,
            "inventory_units": inventory_units
        }, indent=2)

    except Exception as e:
        logger.error(f"Error fetching inventory: {e}", exc_info=True)
        return json.dumps({"error": str(e)})


# ========================================
# Company/Advertiser Tools
# ========================================

@mcp.tool()
async def gam_get_advertisers() -> str:
    """
    Get list of advertisers (companies of type ADVERTISER) from GAM.

    Returns:
        JSON string with advertiser list
    """
    try:
        logger.info("Fetching advertisers from GAM")
        client = get_gam_client()
        if not client:
            return json.dumps({"error": "Failed to initialize GAM client"})

        company_service = client.GetService('CompanyService', version=API_VERSION)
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

        return json.dumps({
            "network_code": NETWORK_CODE,
            "total_advertisers": len(advertisers),
            "advertisers": advertisers
        }, indent=2)

    except Exception as e:
        logger.error(f"Error fetching advertisers: {e}", exc_info=True)
        return json.dumps({"error": str(e)})


@mcp.tool()
async def gam_create_advertiser(name: str, comment: str = "") -> str:
    """
    Create a new advertiser in GAM.

    Args:
        name: Advertiser name
        comment: Optional comment

    Returns:
        JSON string with created advertiser details
    """
    try:
        logger.info(f"Creating advertiser: {name}")
        client = get_gam_client()
        if not client:
            return json.dumps({"error": "Failed to initialize GAM client"})

        company_service = client.GetService('CompanyService', version=API_VERSION)

        company = {
            'name': name,
            'type': 'ADVERTISER',
            'comment': comment
        }

        created_companies = company_service.createCompanies([company])
        advertiser = created_companies[0]

        return json.dumps({
            "id": advertiser.id,
            "name": advertiser.name,
            "type": advertiser.type
        }, indent=2)

    except Exception as e:
        logger.error(f"Error creating advertiser: {e}", exc_info=True)
        return json.dumps({"error": str(e)})


# ========================================
# Order Tools
# ========================================

@mcp.tool()
async def gam_get_orders(advertiser_id: str = "") -> str:
    """
    Get orders from Google Ad Manager.

    Args:
        advertiser_id: Optional filter by advertiser ID

    Returns:
        JSON string with orders
    """
    try:
        logger.info("Fetching orders from GAM")
        client = get_gam_client()
        if not client:
            return json.dumps({"error": "Failed to initialize GAM client"})

        order_service = client.GetService('OrderService', version=API_VERSION)
        statement = ad_manager.StatementBuilder(version=API_VERSION)

        if advertiser_id:
            statement = statement.Where('advertiserId = :advertiserId')
            statement.WithBindVariable('advertiserId', int(advertiser_id))

        statement = statement.Limit(100)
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

        return json.dumps({
            "network_code": NETWORK_CODE,
            "total_results": response.totalResultSetSize if hasattr(response, 'totalResultSetSize') else 0,
            "orders": orders
        }, indent=2)

    except Exception as e:
        logger.error(f"Error fetching orders: {e}", exc_info=True)
        return json.dumps({"error": str(e)})


@mcp.tool()
async def gam_create_order(
    name: str,
    advertiser_id: str,
    trafficker_id: str,
    start_date: str,
    end_date: str,
    notes: str = ""
) -> str:
    """
    Create an order in Google Ad Manager.

    Args:
        name: Order name
        advertiser_id: GAM advertiser ID
        trafficker_id: GAM user ID for trafficker
        start_date: Start date (YYYY-MM-DD)
        end_date: End date (YYYY-MM-DD)
        notes: Optional notes

    Returns:
        JSON string with created order details
    """
    try:
        from datetime import datetime

        logger.info(f"Creating order: {name}")
        client = get_gam_client()
        if not client:
            return json.dumps({"error": "Failed to initialize GAM client"})

        order_service = client.GetService('OrderService', version=API_VERSION)

        start_dt = datetime.strptime(start_date, '%Y-%m-%d')
        end_dt = datetime.strptime(end_date, '%Y-%m-%d')

        order = {
            'name': name,
            'advertiserId': int(advertiser_id),
            'traffickerId': int(trafficker_id),
            'startDateTime': {
                'date': {
                    'year': start_dt.year,
                    'month': start_dt.month,
                    'day': start_dt.day
                },
                'hour': 0,
                'minute': 0,
                'second': 0,
                'timeZoneId': 'America/New_York'
            },
            'endDateTime': {
                'date': {
                    'year': end_dt.year,
                    'month': end_dt.month,
                    'day': end_dt.day
                },
                'hour': 23,
                'minute': 59,
                'second': 59,
                'timeZoneId': 'America/New_York'
            },
            'notes': notes
        }

        created_orders = order_service.createOrders([order])
        created_order = created_orders[0]

        return json.dumps({
            "id": created_order.id,
            "name": created_order.name,
            "advertiser_id": created_order.advertiserId,
            "status": created_order.status
        }, indent=2)

    except Exception as e:
        logger.error(f"Error creating order: {e}", exc_info=True)
        return json.dumps({"error": str(e)})


# ========================================
# Line Item Tools
# ========================================

@mcp.tool()
async def gam_get_line_items(order_id: str = "") -> str:
    """
    Get line items from Google Ad Manager.

    Args:
        order_id: Optional filter by order ID

    Returns:
        JSON string with line items
    """
    try:
        logger.info("Fetching line items from GAM")
        client = get_gam_client()
        if not client:
            return json.dumps({"error": "Failed to initialize GAM client"})

        line_item_service = client.GetService('LineItemService', version=API_VERSION)
        statement = ad_manager.StatementBuilder(version=API_VERSION)

        if order_id:
            statement = statement.Where('orderId = :orderId')
            statement.WithBindVariable('orderId', int(order_id))

        statement = statement.Limit(100)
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
                })

        return json.dumps({
            "network_code": NETWORK_CODE,
            "total_results": response.totalResultSetSize if hasattr(response, 'totalResultSetSize') else 0,
            "line_items": line_items
        }, indent=2)

    except Exception as e:
        logger.error(f"Error fetching line items: {e}", exc_info=True)
        return json.dumps({"error": str(e)})


@mcp.tool()
async def gam_create_line_item(
    name: str,
    order_id: str,
    ad_unit_id: str,
    sizes_json: str,
    cost_per_unit_micros: str,
    impressions_goal: str,
    start_date: str,
    end_date: str,
    geography_json: str = "[]"
) -> str:
    """
    Create a line item in Google Ad Manager.

    Args:
        name: Line item name
        order_id: GAM order ID
        ad_unit_id: GAM ad unit ID to target
        sizes_json: JSON array of sizes [{"width": 728, "height": 90}, ...]
        cost_per_unit_micros: CPM in micros (e.g., "8500000" for $8.50 CPM)
        impressions_goal: Target impressions (e.g., "500000")
        start_date: Start date (YYYY-MM-DD)
        end_date: End date (YYYY-MM-DD)
        geography_json: Optional JSON array of country codes ["US", "CA"]

    Returns:
        JSON string with created line item details
    """
    try:
        from datetime import datetime

        logger.info(f"Creating line item: {name}")
        client = get_gam_client()
        if not client:
            return json.dumps({"error": "Failed to initialize GAM client"})

        line_item_service = client.GetService('LineItemService', version=API_VERSION)

        sizes = json.loads(sizes_json)
        geography = json.loads(geography_json)

        start_dt = datetime.strptime(start_date, '%Y-%m-%d')
        end_dt = datetime.strptime(end_date, '%Y-%m-%d')

        creative_placeholders = [
            {'size': {'width': s['width'], 'height': s['height'], 'isAspectRatio': False}}
            for s in sizes
        ]

        targeting = {
            'inventoryTargeting': {
                'targetedAdUnits': [{
                    'adUnitId': ad_unit_id,
                    'includeDescendants': True
                }]
            }
        }

        if geography:
            country_map = {'US': 2840, 'CA': 2124, 'UK': 2826, 'GB': 2826, 'AU': 2036}
            geo_targeting = [
                {'id': country_map[code], 'displayName': code}
                for code in geography if code in country_map
            ]
            if geo_targeting:
                targeting['geoTargeting'] = {'targetedLocations': geo_targeting}

        line_item = {
            'name': name,
            'orderId': int(order_id),
            'startDateTime': {
                'date': {'year': start_dt.year, 'month': start_dt.month, 'day': start_dt.day},
                'hour': 0, 'minute': 0, 'second': 0, 'timeZoneId': 'America/New_York'
            },
            'endDateTime': {
                'date': {'year': end_dt.year, 'month': end_dt.month, 'day': end_dt.day},
                'hour': 23, 'minute': 59, 'second': 59, 'timeZoneId': 'America/New_York'
            },
            'lineItemType': 'STANDARD',
            'costType': 'CPM',
            'costPerUnit': {'currencyCode': 'USD', 'microAmount': int(cost_per_unit_micros)},
            'primaryGoal': {'goalType': 'LIFETIME', 'unitType': 'IMPRESSIONS', 'units': int(impressions_goal)},
            'targeting': targeting,
            'creativeRotationType': 'OPTIMIZED',
            'creativePlaceholders': creative_placeholders,
            'environmentType': 'BROWSER',
            'companionDeliveryOption': 'OPTIONAL',
            'allowOverbook': True
        }

        created_line_items = line_item_service.createLineItems([line_item])
        created_line_item = created_line_items[0]

        return json.dumps({
            "id": created_line_item.id,
            "name": created_line_item.name,
            "order_id": created_line_item.orderId,
            "status": created_line_item.status
        }, indent=2)

    except Exception as e:
        logger.error(f"Error creating line item: {e}", exc_info=True)
        return json.dumps({"error": str(e)})


# ========================================
# User Tools
# ========================================

@mcp.tool()
async def gam_get_users() -> str:
    """
    Get active users from Google Ad Manager.

    Returns:
        JSON string with user list
    """
    try:
        logger.info("Fetching users from GAM")
        client = get_gam_client()
        if not client:
            return json.dumps({"error": "Failed to initialize GAM client"})

        user_service = client.GetService('UserService', version=API_VERSION)
        statement = (ad_manager.StatementBuilder(version=API_VERSION)
                    .Where('isActive = :isActive')
                    .WithBindVariable('isActive', True)
                    .Limit(100))

        response = user_service.getUsersByStatement(statement.ToStatement())

        users = []
        if hasattr(response, 'results') and response.results:
            for user in response.results:
                users.append({
                    "id": user.id,
                    "name": user.name,
                    "email": user.email if hasattr(user, 'email') else None,
                    "role_name": user.roleName if hasattr(user, 'roleName') else None
                })

        return json.dumps({
            "network_code": NETWORK_CODE,
            "total_users": len(users),
            "users": users
        }, indent=2)

    except Exception as e:
        logger.error(f"Error fetching users: {e}", exc_info=True)
        return json.dumps({"error": str(e)})


def main():
    """Run the MCP server."""
    logger.info("Starting Google Ad Manager MCP Server...")
    logger.info(f"Network Code: {NETWORK_CODE or 'NOT SET'}")
    logger.info(f"API Version: {API_VERSION}")
    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()
