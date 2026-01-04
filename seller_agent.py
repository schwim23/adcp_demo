"""
AdCP Seller Agent

This module implements the seller-side logic for the AdCP protocol demo.
It handles incoming RFPs, generates proposals, and creates orders in GAM.
"""

import json
import logging
from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta
from pathlib import Path
import uuid

from adcp_protocol import (
    RequestForProposal,
    ProposalResponse,
    ProposalLineItem,
    ProductOffering,
    Order,
    OrderConfirmation,
    GAMOrderDetails,
    MessageStatus,
    AdFormat,
    PricingModel,
    AdSize,
    TargetingCriteria,
)

logger = logging.getLogger(__name__)


class SellerAgent:
    """
    AdCP Seller Agent that manages ad inventory and responds to buyer requests.
    """

    def __init__(self, ad_products_path: str = None):
        """
        Initialize the seller agent.

        Args:
            ad_products_path: Path to ad products catalog JSON
        """
        self.seller_id = "seller-gam-demo"
        self.seller_name = "GAM AdCP Demo Seller"

        # Default to ad_products.json in the same directory as this script
        if ad_products_path is None:
            script_dir = Path(__file__).parent
            ad_products_path = str(script_dir / "ad_products.json")

        self.ad_products = self._load_ad_products(ad_products_path)
        logger.info(f"Seller agent initialized with {len(self.ad_products)} products from {ad_products_path}")

    def _load_ad_products(self, path: str) -> List[Dict[str, Any]]:
        """Load ad products from JSON catalog."""
        try:
            catalog_path = Path(path)
            if not catalog_path.exists():
                logger.warning(f"Ad products catalog not found: {path}")
                return []

            with open(catalog_path, 'r') as f:
                catalog = json.load(f)
                return catalog.get('products', [])
        except Exception as e:
            logger.error(f"Failed to load ad products: {e}")
            return []

    def process_rfp(self, rfp: RequestForProposal) -> ProposalResponse:
        """
        Process an RFP and generate a proposal.

        Args:
            rfp: Request for Proposal from buyer

        Returns:
            Proposal response with matching products
        """
        logger.info(f"Processing RFP {rfp.rfp_id} from buyer {rfp.buyer_id}")

        # Find matching products
        matching_products = self._find_matching_products(rfp)

        if not matching_products:
            logger.warning(f"No matching products found for RFP {rfp.rfp_id}")
            # Return empty proposal
            return self._create_empty_proposal(rfp)

        # Generate line items from matching products
        line_items = self._generate_line_items(rfp, matching_products)

        # Calculate total price
        total_price = sum(item.total_price_usd for item in line_items)

        # Create proposal
        proposal = ProposalResponse(
            proposal_id=f"PROP-{uuid.uuid4().hex[:8].upper()}",
            rfp_id=rfp.rfp_id,
            seller_id=self.seller_id,
            seller_name=self.seller_name,
            line_items=line_items,
            total_price_usd=round(total_price, 2),
            notes=f"Proposal for {rfp.campaign_name}. Includes {len(line_items)} line item(s).",
            valid_until=(datetime.utcnow() + timedelta(days=7)).isoformat()
        )

        logger.info(f"Generated proposal {proposal.proposal_id} with {len(line_items)} line items, total: ${total_price:.2f}")
        return proposal

    def _find_matching_products(self, rfp: RequestForProposal) -> List[Dict[str, Any]]:
        """
        Find ad products that match RFP requirements.

        Args:
            rfp: Request for Proposal

        Returns:
            List of matching product dictionaries
        """
        matching = []
        requirements = rfp.requirements

        for product in self.ad_products:
            # Check format match
            if product['format'] != requirements.format.value:
                continue

            # Check if product has any matching sizes
            product_sizes = {(s['width'], s['height']) for s in product['sizes']}
            required_sizes = {(s.width, s.height) for s in requirements.sizes}

            if not product_sizes.intersection(required_sizes):
                continue

            # Check geography targeting (simplified - any overlap is good)
            if requirements.targeting.geography:
                product_geo = set(product['targeting']['geography'])
                required_geo = set(requirements.targeting.geography)
                if not product_geo.intersection(required_geo):
                    continue

            # Check if pricing model matches
            if product['pricing']['model'] != requirements.preferred_pricing_model.value:
                # For demo, we'll be flexible with pricing model
                pass

            # Product matches!
            matching.append(product)

        return matching

    def _generate_line_items(
        self,
        rfp: RequestForProposal,
        products: List[Dict[str, Any]]
    ) -> List[ProposalLineItem]:
        """
        Generate proposal line items from matching products.

        Args:
            rfp: Request for Proposal
            products: Matching products

        Returns:
            List of proposal line items
        """
        line_items = []
        requirements = rfp.requirements

        # Calculate impressions per product if goal is specified
        impressions_per_product = None
        if requirements.impressions_goal:
            impressions_per_product = requirements.impressions_goal // len(products)

        for product in products:
            # Get matching sizes from this product
            product_sizes = {(s['width'], s['height']): s for s in product['sizes']}
            required_sizes = {(s.width, s.height): s for s in requirements.sizes}
            matching_sizes = set(product_sizes.keys()).intersection(set(required_sizes.keys()))

            # Convert to AdSize objects
            sizes = [
                AdSize(
                    width=w,
                    height=h,
                    name=product_sizes[(w, h)].get('name')
                )
                for w, h in matching_sizes
            ]

            # Calculate quantity (impressions for CPM)
            if impressions_per_product:
                quantity = impressions_per_product
            else:
                # Estimate impressions from budget
                rate = product['pricing']['rate_usd']
                quantity = int((requirements.budget_usd / len(products)) * 1000 / rate)

            # Create product offering
            offering = ProductOffering(
                product_id=product['product_id'],
                product_name=product['product_name'],
                format=AdFormat(product['format']),
                sizes=sizes,
                pricing_model=PricingModel(product['pricing']['model']),
                rate_usd=product['pricing']['rate_usd'],
                estimated_impressions=quantity,
                description=product['description']
            )

            # Calculate pricing
            rate = product['pricing']['rate_usd']
            unit_price = rate  # CPM rate
            total_price = (quantity / 1000) * rate  # For CPM

            # Create line item
            line_item = ProposalLineItem(
                line_item_id=f"LI-{uuid.uuid4().hex[:8].upper()}",
                product=offering,
                quantity=quantity,
                unit_price_usd=round(unit_price, 2),
                total_price_usd=round(total_price, 2),
                targeting=TargetingCriteria(
                    geography=requirements.targeting.geography,
                    device_types=requirements.targeting.device_types,
                    content_categories=requirements.targeting.content_categories
                ),
                start_date=requirements.start_date,
                end_date=requirements.end_date
            )

            line_items.append(line_item)

        return line_items

    def _create_empty_proposal(self, rfp: RequestForProposal) -> ProposalResponse:
        """Create an empty proposal when no products match."""
        return ProposalResponse(
            proposal_id=f"PROP-{uuid.uuid4().hex[:8].upper()}",
            rfp_id=rfp.rfp_id,
            seller_id=self.seller_id,
            seller_name=self.seller_name,
            line_items=[],
            total_price_usd=0.0,
            notes="Unfortunately, no matching inventory available for your requirements.",
            valid_until=(datetime.utcnow() + timedelta(days=7)).isoformat()
        )

    def create_order_confirmation(
        self,
        order: Order,
        gam_order_id: Optional[str] = None,
        gam_line_item_ids: Optional[List[str]] = None
    ) -> OrderConfirmation:
        """
        Create an order confirmation.

        Args:
            order: Accepted order from buyer
            gam_order_id: GAM order ID (if created)
            gam_line_item_ids: GAM line item IDs (if created)

        Returns:
            Order confirmation
        """
        confirmation = OrderConfirmation(
            confirmation_id=f"CONF-{uuid.uuid4().hex[:8].upper()}",
            order_id=order.order_id,
            status=MessageStatus.ACCEPTED,
            message=f"Order confirmed and created in Google Ad Manager"
        )

        if gam_order_id:
            confirmation.gam_details = GAMOrderDetails(
                gam_order_id=gam_order_id,
                gam_order_name=f"AdCP Order {order.order_id}",
                gam_line_item_ids=gam_line_item_ids or [],
                network_code="10236567"  # Your network code
            )

        logger.info(f"Created order confirmation {confirmation.confirmation_id} for order {order.order_id}")
        return confirmation


# Singleton instance
_seller_agent_instance = None


def get_seller_agent() -> SellerAgent:
    """Get the singleton seller agent instance."""
    global _seller_agent_instance
    if _seller_agent_instance is None:
        _seller_agent_instance = SellerAgent()
    return _seller_agent_instance


if __name__ == "__main__":
    # Test the seller agent
    from adcp_protocol import create_rfp_example

    agent = SellerAgent()
    rfp = create_rfp_example()

    print("=" * 60)
    print("Testing Seller Agent")
    print("=" * 60)

    print("\nRFP:")
    print(json.dumps(rfp.model_dump(), indent=2))

    proposal = agent.process_rfp(rfp)

    print("\nProposal:")
    print(json.dumps(proposal.model_dump(), indent=2))
