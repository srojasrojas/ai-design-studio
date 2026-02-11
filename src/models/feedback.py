"""Feedback models - Human-in-the-loop approval and feedback."""
from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime
from enum import Enum


class ApprovalStatus(str, Enum):
    """Approval decision from human reviewer."""
    APPROVED = "approved"
    REJECTED = "rejected"
    NEEDS_REVISION = "needs_revision"


class HumanFeedback(BaseModel):
    """
    Human feedback for a specific proposal.
    This is step 3-4 of the workflow.
    """
    proposal_id: str = Field(
        ...,
        description="ID of the proposal being reviewed"
    )
    reviewer: str = Field(
        ...,
        description="Name or ID of the human reviewer"
    )
    status: ApprovalStatus = Field(
        ...,
        description="Approval decision"
    )
    comments: Optional[str] = Field(
        default=None,
        description="General comments about the proposal"
    )
    revision_instructions: Optional[str] = Field(
        default=None,
        description="Specific instructions for revision (if needs_revision)"
    )
    
    # Specific feedback areas
    image_feedback: Optional[str] = Field(
        default=None,
        description="Feedback specific to the image"
    )
    text_feedback: Optional[str] = Field(
        default=None,
        description="Feedback specific to the suggested text"
    )
    brand_compliance: bool = Field(
        default=True,
        description="Whether the proposal complies with brand guidelines"
    )
    brand_issues: Optional[str] = Field(
        default=None,
        description="Description of brand compliance issues (if any)"
    )
    
    # Rating (optional)
    rating: Optional[int] = Field(
        default=None,
        ge=1,
        le=5,
        description="Rating from 1-5 (optional)"
    )
    
    created_at: datetime = Field(
        default_factory=datetime.now
    )

    class Config:
        use_enum_values = True
        json_schema_extra = {
            "example": {
                "proposal_id": "prop-001-v1",
                "reviewer": "maria.garcia",
                "status": "needs_revision",
                "comments": "Buen concepto general, pero necesita ajustes",
                "revision_instructions": "Hacer el texto más visible y usar tonos más cálidos",
                "brand_compliance": True,
                "rating": 3
            }
        }


class ReviewSession(BaseModel):
    """
    A review session containing feedback for multiple proposals.
    """
    brief_id: str = Field(
        ...,
        description="ID of the brief being reviewed"
    )
    iteration: int = Field(
        default=1,
        description="Current iteration/round of review"
    )
    feedbacks: list[HumanFeedback] = Field(
        default_factory=list,
        description="Feedback for each proposal"
    )
    overall_comments: Optional[str] = Field(
        default=None,
        description="Overall comments about the proposal set"
    )
    selected_proposal_id: Optional[str] = Field(
        default=None,
        description="ID of the final selected proposal (if approved)"
    )
    completed_at: Optional[datetime] = Field(
        default=None,
        description="When the review was completed"
    )
    
    @property
    def has_approved(self) -> bool:
        """Check if any proposal was approved."""
        return any(f.status == ApprovalStatus.APPROVED for f in self.feedbacks)
    
    @property
    def needs_new_iteration(self) -> bool:
        """Check if we need another iteration."""
        return any(f.status == ApprovalStatus.NEEDS_REVISION for f in self.feedbacks)
