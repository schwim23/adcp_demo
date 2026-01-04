"""
GAM Integration Module

Handles real order and line item creation in Google Ad Manager.
"""

import logging
from typing import Dict, List, Optional, Any
from datetime import datetime
from googleads import ad_manager

logger = logging.getLogger(__name__)


class GAMOrderCreator:
    """Handles creation of orders and line items in Google Ad Manager."""

    def __init__(self, client, network_code: str, api_version: str):
        """
        Initialize GAM Order Creator.

        Args:
            client: GAM API client
            network_code: GAM network code
            api_version: API version (e.g., v202502)
        """
        self.client = client
        self.network_code = network_code
        self.api_version = api_version
        self._default_trafficker_id = None

    def get_default_trafficker_id(self) -> int:
        """
        Get a valid trafficker (user) ID from the GAM account.

        Returns:
            User ID to use as trafficker
        """
        if self._default_trafficker_id:
            return self._default_trafficker_id

        try:
            user_service = self.client.GetService('UserService', version=self.api_version)

            # Get current user or first active user
            statement = (ad_manager.StatementBuilder(version=self.api_version)
                        .Where('isActive = :isActive')
                        .WithBindVariable('isActive', True)
                        .Limit(1))

            response = user_service.getUsersByStatement(statement.ToStatement())

            if hasattr(response, 'results') and response.results:
                self._default_trafficker_id = response.results[0].id
                logger.info(f"Using trafficker ID: {self._default_trafficker_id}")
                return self._default_trafficker_id
            else:
                raise Exception("No active users found in GAM account")

        except Exception as e:
            logger.error(f"Error getting trafficker ID: {e}", exc_info=True)
            raise

    def get_or_create_advertiser(self, buyer_id: str, buyer_name: str) -> int:
        """
        Get or create an advertiser for the buyer.

        Args:
            buyer_id: Unique buyer identifier
            buyer_name: Buyer company name

        Returns:
            GAM advertiser ID
        """
        try:
            company_service = self.client.GetService('CompanyService', version=self.api_version)

            # Search for existing advertiser by name
            statement = (ad_manager.StatementBuilder(version=self.api_version)
                        .Where('name = :name AND type = :type')
                        .WithBindVariable('name', buyer_name)
                        .WithBindVariable('type', 'ADVERTISER')
                        .Limit(1))

            response = company_service.getCompaniesByStatement(statement.ToStatement())

            if hasattr(response, 'results') and response.results:
                advertiser_id = response.results[0].id
                logger.info(f"Found existing advertiser: {buyer_name} (ID: {advertiser_id})")
                return advertiser_id

            # Create new advertiser if not found
            logger.info(f"Creating new advertiser: {buyer_name}")

            company = {
                'name': buyer_name,
                'type': 'ADVERTISER',
                'comment': f'Created via AdCP protocol for buyer: {buyer_id}'
            }

            created_companies = company_service.createCompanies([company])
            advertiser_id = created_companies[0].id

            logger.info(f"Created advertiser: {buyer_name} (ID: {advertiser_id})")
            return advertiser_id

        except Exception as e:
            logger.error(f"Error getting/creating advertiser: {e}", exc_info=True)
            raise

    def create_order(
        self,
        order_name: str,
        advertiser_id: int,
        start_date: str,
        end_date: str,
        notes: Optional[str] = None
    ) -> int:
        """
        Create an order in GAM.

        Args:
            order_name: Name for the order
            advertiser_id: GAM advertiser ID
            start_date: Start date (YYYY-MM-DD)
            end_date: End date (YYYY-MM-DD)
            notes: Optional notes

        Returns:
            GAM order ID
        """
        try:
            order_service = self.client.GetService('OrderService', version=self.api_version)

            # Get a valid trafficker ID
            trafficker_id = self.get_default_trafficker_id()

            # Parse dates
            start_dt = datetime.strptime(start_date, '%Y-%m-%d')
            end_dt = datetime.strptime(end_date, '%Y-%m-%d')

            # Create order
            order = {
                'name': order_name,
                'advertiserId': advertiser_id,
                'traffickerId': trafficker_id,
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
                'notes': notes or f'Created via AdCP protocol on {datetime.utcnow().isoformat()}'
            }

            created_orders = order_service.createOrders([order])
            order_id = created_orders[0].id

            logger.info(f"Created GAM order: {order_name} (ID: {order_id})")
            return order_id

        except Exception as e:
            logger.error(f"Error creating order: {e}", exc_info=True)
            logger.error(f"Order details - name: {order_name}, advertiser_id: {advertiser_id}, start: {start_date}, end: {end_date}")
            raise Exception(f"Failed to create GAM order '{order_name}': {str(e)}")

    def create_line_item(
        self,
        line_item_name: str,
        order_id: int,
        ad_unit_id: str,
        sizes: List[Dict[str, int]],
        cost_per_unit_micros: int,
        impressions_goal: int,
        start_date: str,
        end_date: str,
        targeting_geography: Optional[List[str]] = None
    ) -> int:
        """
        Create a line item in GAM.

        Args:
            line_item_name: Name for the line item
            order_id: GAM order ID
            ad_unit_id: GAM ad unit ID to target
            sizes: List of ad sizes [{"width": 728, "height": 90}, ...]
            cost_per_unit_micros: CPM in micros (e.g., $10 CPM = 10000000 micros)
            impressions_goal: Target number of impressions
            start_date: Start date (YYYY-MM-DD)
            end_date: End date (YYYY-MM-DD)
            targeting_geography: Optional list of country codes (e.g., ["US", "CA"])

        Returns:
            GAM line item ID
        """
        try:
            line_item_service = self.client.GetService('LineItemService', version=self.api_version)
            network_service = self.client.GetService('NetworkService', version=self.api_version)

            # Get root ad unit ID
            current_network = network_service.getCurrentNetwork()
            root_ad_unit_id = current_network.effectiveRootAdUnitId

            # Parse dates
            start_dt = datetime.strptime(start_date, '%Y-%m-%d')
            end_dt = datetime.strptime(end_date, '%Y-%m-%d')

            # Create creative placeholders (one per size)
            creative_placeholders = []
            for size in sizes:
                creative_placeholders.append({
                    'size': {
                        'width': size['width'],
                        'height': size['height'],
                        'isAspectRatio': False
                    }
                })

            # Build targeting
            targeting = {
                'inventoryTargeting': {
                    'targetedAdUnits': [
                        {
                            'adUnitId': ad_unit_id,
                            'includeDescendants': True
                        }
                    ]
                }
            }

            # Add geography targeting if provided
            if targeting_geography:
                geo_targeting = []
                for country_code in targeting_geography:
                    # GAM uses numeric IDs for countries
                    # For demo, we'll use US=2840, CA=2124, UK=2826, AU=2036
                    country_map = {
                        'US': 2840,
                        'CA': 2124,
                        'UK': 2826,
                        'GB': 2826,  # UK alias
                        'AU': 2036
                    }
                    if country_code in country_map:
                        geo_targeting.append({
                            'id': country_map[country_code],
                            'displayName': country_code
                        })

                if geo_targeting:
                    targeting['geoTargeting'] = {
                        'targetedLocations': geo_targeting
                    }

            # Create line item
            line_item = {
                'name': line_item_name,
                'orderId': order_id,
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
                'lineItemType': 'STANDARD',
                'costType': 'CPM',
                'costPerUnit': {
                    'currencyCode': 'USD',
                    'microAmount': cost_per_unit_micros
                },
                'primaryGoal': {
                    'goalType': 'LIFETIME',
                    'unitType': 'IMPRESSIONS',
                    'units': impressions_goal
                },
                'targeting': targeting,
                'creativeRotationType': 'OPTIMIZED',
                'creativePlaceholders': creative_placeholders,
                'environmentType': 'BROWSER',
                'companionDeliveryOption': 'OPTIONAL',
                'allowOverbook': True
            }

            created_line_items = line_item_service.createLineItems([line_item])
            line_item_id = created_line_items[0].id

            logger.info(f"Created GAM line item: {line_item_name} (ID: {line_item_id})")
            return line_item_id

        except Exception as e:
            logger.error(f"Error creating line item: {e}", exc_info=True)
            logger.error(f"Line item details - name: {line_item_name}, order_id: {order_id}, ad_unit_id: {ad_unit_id}")
            raise Exception(f"Failed to create GAM line item '{line_item_name}': {str(e)}")


def create_gam_order_from_adcp(
    client,
    network_code: str,
    api_version: str,
    order_data: Dict[str, Any],
    proposal_data: Dict[str, Any],
    ad_products: List[Dict[str, Any]],
    advertiser_id: Optional[int] = None
) -> Dict[str, Any]:
    """
    Create a complete order in GAM from AdCP order and proposal data.

    Args:
        client: GAM API client
        network_code: GAM network code
        api_version: API version
        order_data: AdCP Order object as dict
        proposal_data: Original proposal data
        ad_products: Ad products catalog
        advertiser_id: Optional existing advertiser ID to use

    Returns:
        Dictionary with GAM order and line item IDs
    """
    creator = GAMOrderCreator(client, network_code, api_version)

    try:
        # Get or create advertiser
        if advertiser_id is None:
            advertiser_id = creator.get_or_create_advertiser(
                buyer_id=order_data['buyer_id'],
                buyer_name=order_data['buyer_name']
            )
        else:
            logger.info(f"Using existing advertiser ID: {advertiser_id}")

        # Extract dates from first line item in proposal
        first_line_item = proposal_data['line_items'][0]
        start_date = first_line_item['start_date']
        end_date = first_line_item['end_date']

        # Create order
        order_name = f"AdCP Order {order_data['order_id']}"
        gam_order_id = creator.create_order(
            order_name=order_name,
            advertiser_id=advertiser_id,
            start_date=start_date,
            end_date=end_date,
            notes=f"AdCP Protocol Order\nProposal: {proposal_data['proposal_id']}\nBuyer: {order_data['buyer_name']}"
        )

        # Create line items
        gam_line_item_ids = []
        for idx, proposal_line_item in enumerate(proposal_data['line_items']):
            product = proposal_line_item['product']

            # Find the product in catalog to get GAM ad unit ID
            ad_unit_id = None
            for prod in ad_products:
                if prod['product_id'] == product['product_id']:
                    ad_unit_id = prod['gam_ad_unit_id']
                    break

            if not ad_unit_id:
                logger.warning(f"Could not find ad unit for product {product['product_id']}")
                continue

            # Convert CPM to micros ($8.50 -> 8500000 micros)
            cost_per_unit_micros = int(product['rate_usd'] * 1000000)

            # Create line item
            line_item_name = f"{order_name} - {product['product_name']}"
            gam_line_item_id = creator.create_line_item(
                line_item_name=line_item_name,
                order_id=gam_order_id,
                ad_unit_id=ad_unit_id,
                sizes=[{'width': s.width, 'height': s.height} for s in product['sizes']],
                cost_per_unit_micros=cost_per_unit_micros,
                impressions_goal=proposal_line_item['quantity'],
                start_date=proposal_line_item['start_date'],
                end_date=proposal_line_item['end_date'],
                targeting_geography=proposal_line_item['targeting'].geography if proposal_line_item.get('targeting') else None
            )

            gam_line_item_ids.append(str(gam_line_item_id))

        return {
            'gam_order_id': str(gam_order_id),
            'gam_order_name': order_name,
            'gam_line_item_ids': gam_line_item_ids,
            'network_code': network_code,
            'advertiser_id': str(advertiser_id)
        }

    except Exception as e:
        logger.error(f"Error creating GAM order from AdCP: {e}", exc_info=True)
        raise
