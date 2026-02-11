"""Session model - Complete generation session with version history."""
from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime
from enum import Enum

from .brief import Brief
from .proposal import ProposalSet, ImageProposal
from .feedback import ReviewSession, HumanFeedback


class SessionStatus(str, Enum):
    """Overall status of the generation session."""
    DRAFT = "draft"
    GENERATING = "generating"
    PENDING_REVIEW = "pending_review"
    IN_REVISION = "in_revision"
    COMPLETED = "completed"
    CANCELLED = "cancelled"


class PromptVersion(BaseModel):
    """Record of a prompt version used in generation."""
    version: int
    prompt: str
    negative_prompt: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.now)
    feedback_incorporated: Optional[str] = None


class GenerationSession(BaseModel):
    """
    Complete generation session tracking the full workflow.
    This is the main entity that ties everything together.
    """
    id: str = Field(
        ...,
        description="Unique session identifier"
    )
    brief: Brief = Field(
        ...,
        description="The original brief"
    )
    status: SessionStatus = Field(
        default=SessionStatus.DRAFT,
        description="Current status of the session"
    )
    
    # Proposal history (each iteration)
    proposal_sets: list[ProposalSet] = Field(
        default_factory=list,
        description="All proposal sets generated (one per iteration)"
    )
    
    # Review history
    review_sessions: list[ReviewSession] = Field(
        default_factory=list,
        description="All review sessions"
    )
    
    # Prompt version history (for traceability)
    prompt_versions: list[PromptVersion] = Field(
        default_factory=list,
        description="History of prompts used"
    )
    
    # Final output
    final_proposal: Optional[ImageProposal] = Field(
        default=None,
        description="The final approved proposal"
    )
    
    # Metadata
    created_at: datetime = Field(default_factory=datetime.now)
    updated_at: datetime = Field(default_factory=datetime.now)
    completed_at: Optional[datetime] = None
    
    # Stats
    total_iterations: int = Field(
        default=0,
        description="Total number of iterations"
    )
    total_proposals_generated: int = Field(
        default=0,
        description="Total proposals generated across all iterations"
    )

    class Config:
        use_enum_values = True

    def add_proposal_set(self, proposal_set: ProposalSet) -> None:
        """Add a new proposal set and update stats."""
        self.proposal_sets.append(proposal_set)
        self.total_iterations = len(self.proposal_sets)
        self.total_proposals_generated += len(proposal_set.proposals)
        self.updated_at = datetime.now()
        self.status = SessionStatus.PENDING_REVIEW
    
    def add_review(self, review: ReviewSession) -> None:
        """Add a review session and update status."""
        self.review_sessions.append(review)
        self.updated_at = datetime.now()
        
        if review.has_approved and review.selected_proposal_id:
            self.status = SessionStatus.COMPLETED
            self.completed_at = datetime.now()
            # Find and set the final proposal
            for ps in self.proposal_sets:
                for p in ps.proposals:
                    if p.id == review.selected_proposal_id:
                        self.final_proposal = p
                        break
        elif review.needs_new_iteration:
            self.status = SessionStatus.IN_REVISION
    
    def add_prompt_version(self, prompt: str, negative_prompt: Optional[str] = None, 
                           feedback: Optional[str] = None) -> PromptVersion:
        """Record a new prompt version."""
        version = PromptVersion(
            version=len(self.prompt_versions) + 1,
            prompt=prompt,
            negative_prompt=negative_prompt,
            feedback_incorporated=feedback
        )
        self.prompt_versions.append(version)
        return version
    
    @property
    def current_iteration(self) -> int:
        """Get current iteration number."""
        return len(self.proposal_sets)
    
    @property
    def latest_proposals(self) -> Optional[ProposalSet]:
        """Get the most recent proposal set."""
        return self.proposal_sets[-1] if self.proposal_sets else None
    
    def get_summary(self) -> dict:
        """Get a summary of the session for logging/display."""
        return {
            "session_id": self.id,
            "brief_title": self.brief.title,
            "status": self.status,
            "iterations": self.total_iterations,
            "total_proposals": self.total_proposals_generated,
            "created_at": self.created_at.isoformat(),
            "completed_at": self.completed_at.isoformat() if self.completed_at else None
        }
