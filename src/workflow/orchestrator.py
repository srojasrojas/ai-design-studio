"""Workflow orchestrator - Manages the complete generation workflow."""
import json
import os
from datetime import datetime
from typing import Optional
import uuid

from ..models.brief import Brief
from ..models.proposal import ProposalSet, ProposalStatus
from ..models.feedback import HumanFeedback, ReviewSession, ApprovalStatus
from ..models.session import GenerationSession, SessionStatus
from ..agents.image_generator import ImageGeneratorAgent
from ..config import Settings


class WorkflowOrchestrator:
    """
    Orchestrates the complete banner generation workflow:
    1. Brief → 2. Generate Proposals → 3. Human Review → 4. Iterate → 5. Final Delivery
    """
    
    def __init__(self, settings: Settings):
        self.settings = settings
        self.image_generator = ImageGeneratorAgent(
            api_key=settings.openai_api_key,
            model=settings.openai_model,
            image_model=settings.image_model,
            output_dir=settings.images_dir
        )
        self.sessions_dir = settings.sessions_dir
        os.makedirs(self.sessions_dir, exist_ok=True)
    
    async def start_session(self, brief: Brief) -> GenerationSession:
        """
        Start a new generation session from a brief.
        
        Args:
            brief: The creative brief
            
        Returns:
            A new GenerationSession ready for proposal generation
        """
        session_id = f"session-{datetime.now().strftime('%Y%m%d-%H%M%S')}-{uuid.uuid4().hex[:6]}"
        
        session = GenerationSession(
            id=session_id,
            brief=brief,
            status=SessionStatus.DRAFT
        )
        
        if self.settings.auto_save_sessions:
            self._save_session(session)
        
        return session
    
    async def generate_proposals(self, session: GenerationSession) -> GenerationSession:
        """
        Generate proposals for a session.
        
        Args:
            session: The current session
            
        Returns:
            Updated session with new proposals
        """
        session.status = SessionStatus.GENERATING
        
        # Get feedback from previous iteration if exists
        previous_feedback = None
        if session.review_sessions:
            last_review = session.review_sessions[-1]
            previous_feedback = [
                f for f in last_review.feedbacks 
                if f.status == ApprovalStatus.NEEDS_REVISION
            ]
        
        # Generate new proposal set
        proposal_set = await self.image_generator.generate_proposals(
            brief=session.brief,
            iteration=session.current_iteration + 1,
            previous_feedback=previous_feedback
        )
        
        session.add_proposal_set(proposal_set)
        
        # Record prompts for traceability
        for proposal in proposal_set.proposals:
            session.add_prompt_version(
                prompt=proposal.prompt_used,
                negative_prompt=proposal.negative_prompt,
                feedback=str(previous_feedback) if previous_feedback else None
            )
        
        if self.settings.auto_save_sessions:
            self._save_session(session)
        
        return session
    
    def submit_review(
        self, 
        session: GenerationSession, 
        feedbacks: list[HumanFeedback],
        overall_comments: Optional[str] = None,
        selected_proposal_id: Optional[str] = None
    ) -> GenerationSession:
        """
        Submit human review feedback for the current proposals.
        
        Args:
            session: The current session
            feedbacks: List of feedback for each proposal
            overall_comments: General comments about the batch
            selected_proposal_id: ID of approved proposal (if any)
            
        Returns:
            Updated session with review recorded
        """
        review = ReviewSession(
            brief_id=session.brief.id,
            iteration=session.current_iteration,
            feedbacks=feedbacks,
            overall_comments=overall_comments,
            selected_proposal_id=selected_proposal_id,
            completed_at=datetime.now()
        )
        
        # Update proposal statuses based on feedback
        if session.latest_proposals:
            for feedback in feedbacks:
                for proposal in session.latest_proposals.proposals:
                    if proposal.id == feedback.proposal_id:
                        proposal.status = ProposalStatus(feedback.status)
        
        session.add_review(review)
        
        if self.settings.auto_save_sessions:
            self._save_session(session)
        
        return session
    
    async def iterate(self, session: GenerationSession) -> GenerationSession:
        """
        Run another iteration if needed based on feedback.
        
        Args:
            session: The current session
            
        Returns:
            Updated session with new proposals if iteration was needed
        """
        if session.status != SessionStatus.IN_REVISION:
            return session
        
        if session.total_iterations >= self.settings.max_iterations:
            print(f"⚠️ Maximum iterations ({self.settings.max_iterations}) reached")
            return session
        
        return await self.generate_proposals(session)
    
    def finalize_session(
        self, 
        session: GenerationSession,
        selected_proposal_id: str
    ) -> GenerationSession:
        """
        Finalize the session with a selected proposal.
        
        Args:
            session: The current session
            selected_proposal_id: ID of the final selected proposal
            
        Returns:
            Completed session
        """
        # Find the selected proposal
        for ps in session.proposal_sets:
            for proposal in ps.proposals:
                if proposal.id == selected_proposal_id:
                    proposal.status = ProposalStatus.APPROVED
                    session.final_proposal = proposal
                    break
        
        session.status = SessionStatus.COMPLETED
        session.completed_at = datetime.now()
        
        if self.settings.auto_save_sessions:
            self._save_session(session)
        
        return session
    
    def get_session_status(self, session: GenerationSession) -> dict:
        """Get a summary of the current session status."""
        return {
            "session_id": session.id,
            "status": session.status,
            "brief_title": session.brief.title,
            "current_iteration": session.current_iteration,
            "total_proposals": session.total_proposals_generated,
            "pending_review": session.latest_proposals.pending_count if session.latest_proposals else 0,
            "has_approved": session.final_proposal is not None,
            "created_at": session.created_at.isoformat(),
            "updated_at": session.updated_at.isoformat()
        }
    
    def _save_session(self, session: GenerationSession) -> str:
        """Save session to disk for persistence and traceability."""
        filepath = os.path.join(self.sessions_dir, f"{session.id}.json")
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(session.model_dump(mode='json'), f, indent=2, ensure_ascii=False)
        
        return filepath
    
    def load_session(self, session_id: str) -> GenerationSession:
        """Load a session from disk."""
        filepath = os.path.join(self.sessions_dir, f"{session_id}.json")
        
        with open(filepath, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        return GenerationSession.model_validate(data)
    
    def list_sessions(self) -> list[dict]:
        """List all saved sessions."""
        sessions = []
        
        for filename in os.listdir(self.sessions_dir):
            if filename.endswith('.json'):
                filepath = os.path.join(self.sessions_dir, filename)
                with open(filepath, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    sessions.append({
                        "id": data["id"],
                        "brief_title": data["brief"]["title"],
                        "status": data["status"],
                        "created_at": data["created_at"]
                    })
        
        return sorted(sessions, key=lambda x: x["created_at"], reverse=True)
