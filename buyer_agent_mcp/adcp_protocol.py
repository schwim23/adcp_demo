"""
AdCP (Ad Commerce Protocol) Message Schemas

This module defines the message types and schemas for the AdCP protocol,
enabling standardized communication between buyer and seller agents.
"""

from typing import List, Optional, Dict, Any
from datetime import datetime
from pydantic import BaseModel, Field
from enum import Enum


class AdFormat(str, Enum):
    """Supported ad formats."""
    DISPLAY = "display"
    VIDEO = "video"
    NATIVE = "native"
    AUDIO = "audio"


class PricingModel(str, Enum):
    """Pricing models."""
    CPM = "CPM"  # Cost per thousand impressions
    CPC = "CPC"  # Cost per click
    CPA = "CPA"  # Cost per action
    FIXED = "FIXED"  # Fixed price


class MessageType(str, Enum):
    """AdCP message types."""
    RFP = "request_for_proposal"
    PROPOSAL = "proposal"
    ORDER = "order"
    ORDER_CONFIRMATION = "order_confirmation"
    CAMPAIGN_REPORT = "campaign_report"


class MessageStatus(str, Enum):
    """Message status."""
    PENDING = "pending"
    ACCEPTED = "accepted"
    REJECTED = "rejected"
    COMPLETED = "completed"
    CANCELLED = "cancelled"


# === Request for Proposal (RFP) - Buyer → Seller ===

class AdSize(BaseModel):
    """Ad size specification."""
    width: int
    height: int
    name: Optional[str] = None


class TargetingCriteria(BaseModel):
    """Targeting criteria for ad placement."""
    geography: Optional[List[str]] = Field(default_factory=list, description="Country codes (e.g., US, CA, UK)")
    device_types: Optional[List[str]] = Field(default_factory=list, description="Device types (desktop, mobile, tablet)")
    content_categories: Optional[List[str]] = Field(default_factory=list, description="Content categories")
    demographics: Optional[Dict[str, Any]] = Field(default_factory=dict, description="Demographic targeting")


class CampaignRequirements(BaseModel):
    """Campaign requirements from buyer."""
    format: AdFormat
    sizes: List[AdSize]
    targeting: TargetingCriteria
    budget_usd: float = Field(gt=0, description="Total campaign budget in USD")
    impressions_goal: Optional[int] = Field(None, gt=0, description="Desired impression count")
    start_date: str = Field(description="Campaign start date (YYYY-MM-DD)")
    end_date: str = Field(description="Campaign end date (YYYY-MM-DD)")
    preferred_pricing_model: PricingModel = PricingModel.CPM


class RequestForProposal(BaseModel):
    """RFP message from buyer to seller."""
    message_type: MessageType = MessageType.RFP
    rfp_id: str = Field(description="Unique RFP identifier")
    buyer_id: str = Field(description="Buyer identifier")
    campaign_name: str
    requirements: CampaignRequirements
    additional_notes: Optional[str] = None
    timestamp: str = Field(default_factory=lambda: datetime.utcnow().isoformat())


# === Proposal Response - Seller → Buyer ===

class ProductOffering(BaseModel):
    """Seller's product offering."""
    product_id: str
    product_name: str
    format: AdFormat
    sizes: List[AdSize]
    pricing_model: PricingModel
    rate_usd: float = Field(gt=0, description="Rate in USD (CPM, CPC, etc.)")
    estimated_impressions: Optional[int] = None
    description: Optional[str] = None


class ProposalLineItem(BaseModel):
    """A line item in the proposal."""
    line_item_id: str
    product: ProductOffering
    quantity: int = Field(gt=0, description="Number of units (impressions, clicks, etc.)")
    unit_price_usd: float = Field(gt=0)
    total_price_usd: float = Field(gt=0)
    targeting: TargetingCriteria
    start_date: str
    end_date: str


class ProposalResponse(BaseModel):
    """Proposal response from seller to buyer."""
    message_type: MessageType = MessageType.PROPOSAL
    proposal_id: str = Field(description="Unique proposal identifier")
    rfp_id: str = Field(description="Reference to original RFP")
    seller_id: str = Field(description="Seller identifier")
    seller_name: str
    line_items: List[ProposalLineItem]
    total_price_usd: float = Field(gt=0)
    notes: Optional[str] = None
    valid_until: str = Field(description="Proposal expiration date (ISO format)")
    timestamp: str = Field(default_factory=lambda: datetime.utcnow().isoformat())


# === Order - Buyer → Seller ===

class OrderLineItem(BaseModel):
    """Accepted line item in order."""
    proposal_line_item_id: str
    accepted: bool = True
    notes: Optional[str] = None


class Order(BaseModel):
    """Order from buyer accepting proposal."""
    message_type: MessageType = MessageType.ORDER
    order_id: str = Field(description="Unique order identifier")
    proposal_id: str = Field(description="Reference to accepted proposal")
    buyer_id: str
    buyer_name: str
    gam_advertiser_id: str = Field(description="GAM advertiser ID for order creation")
    gam_trafficker_id: Optional[str] = Field(None, description="GAM trafficker/user ID (optional)")
    line_items: List[OrderLineItem]
    total_price_usd: float
    payment_terms: Optional[str] = None
    notes: Optional[str] = None
    timestamp: str = Field(default_factory=lambda: datetime.utcnow().isoformat())


# === Order Confirmation - Seller → Buyer ===

class GAMOrderDetails(BaseModel):
    """Details of created GAM order."""
    gam_order_id: str
    gam_order_name: str
    gam_line_item_ids: List[str]
    network_code: str


class OrderConfirmation(BaseModel):
    """Order confirmation from seller."""
    message_type: MessageType = MessageType.ORDER_CONFIRMATION
    confirmation_id: str
    order_id: str = Field(description="Reference to original order")
    status: MessageStatus
    gam_details: Optional[GAMOrderDetails] = None
    message: str
    timestamp: str = Field(default_factory=lambda: datetime.utcnow().isoformat())


# === Campaign Report - Seller → Buyer ===

class CampaignMetrics(BaseModel):
    """Campaign performance metrics."""
    impressions_delivered: int = 0
    clicks: int = 0
    conversions: int = 0
    spend_usd: float = 0.0
    ctr: float = Field(0.0, description="Click-through rate")
    conversion_rate: float = Field(0.0, description="Conversion rate")


class CampaignReport(BaseModel):
    """Campaign performance report."""
    message_type: MessageType = MessageType.CAMPAIGN_REPORT
    report_id: str
    order_id: str
    campaign_name: str
    report_period_start: str
    report_period_end: str
    metrics: CampaignMetrics
    status: str = Field(description="Campaign status (running, paused, completed)")
    notes: Optional[str] = None
    timestamp: str = Field(default_factory=lambda: datetime.utcnow().isoformat())


# === Utility Functions ===

def validate_message(message_dict: Dict[str, Any], message_type: MessageType) -> BaseModel:
    """
    Validate and parse an AdCP message.

    Args:
        message_dict: Message dictionary
        message_type: Expected message type

    Returns:
        Parsed message object

    Raises:
        ValidationError: If message is invalid
    """
    type_map = {
        MessageType.RFP: RequestForProposal,
        MessageType.PROPOSAL: ProposalResponse,
        MessageType.ORDER: Order,
        MessageType.ORDER_CONFIRMATION: OrderConfirmation,
        MessageType.CAMPAIGN_REPORT: CampaignReport,
    }

    message_class = type_map.get(message_type)
    if not message_class:
        raise ValueError(f"Unknown message type: {message_type}")

    return message_class(**message_dict)


def create_rfp_example() -> RequestForProposal:
    """Create an example RFP for testing."""
    return RequestForProposal(
        rfp_id="RFP-2026-001",
        buyer_id="buyer-acme-corp",
        campaign_name="Spring 2026 Product Launch",
        requirements=CampaignRequirements(
            format=AdFormat.DISPLAY,
            sizes=[
                AdSize(width=728, height=90, name="leaderboard"),
                AdSize(width=300, height=250, name="medium_rectangle")
            ],
            targeting=TargetingCriteria(
                geography=["US", "CA"],
                device_types=["desktop", "mobile"],
                content_categories=["technology", "business"]
            ),
            budget_usd=5000.00,
            impressions_goal=500000,
            start_date="2026-03-01",
            end_date="2026-03-31",
            preferred_pricing_model=PricingModel.CPM
        ),
        additional_notes="Looking for premium homepage placements"
    )


if __name__ == "__main__":
    # Example usage
    rfp = create_rfp_example()
    print("Example RFP:")
    print(rfp.model_dump_json(indent=2))
