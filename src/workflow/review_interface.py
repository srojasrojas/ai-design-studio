"""Human-in-the-Loop CLI interface for reviewing proposals."""
from typing import Optional
import os

from ..models.proposal import ProposalSet, ImageProposal
from ..models.feedback import HumanFeedback, ApprovalStatus


class ReviewInterface:
    """
    Simple CLI interface for human review of proposals.
    Can be extended to web UI or other interfaces.
    """
    
    def __init__(self, open_images: bool = True):
        self.open_images = open_images
    
    def review_proposals(
        self, 
        proposal_set: ProposalSet,
        reviewer_name: str = "reviewer"
    ) -> list[HumanFeedback]:
        """
        Interactive review of a proposal set.
        
        Args:
            proposal_set: The proposals to review
            reviewer_name: Name of the reviewer
            
        Returns:
            List of feedback for each proposal
        """
        print("\n" + "="*60)
        print(f"📋 REVISIÓN DE PROPUESTAS - Iteración {proposal_set.iteration}")
        print(f"   Brief ID: {proposal_set.brief_id}")
        print(f"   Propuestas: {len(proposal_set.proposals)}")
        print("="*60)
        
        feedbacks = []
        
        for i, proposal in enumerate(proposal_set.proposals, 1):
            feedback = self._review_single_proposal(proposal, i, len(proposal_set.proposals), reviewer_name)
            feedbacks.append(feedback)
        
        # Summary
        self._show_review_summary(feedbacks)
        
        return feedbacks
    
    def _review_single_proposal(
        self, 
        proposal: ImageProposal, 
        number: int, 
        total: int,
        reviewer_name: str
    ) -> HumanFeedback:
        """Review a single proposal interactively."""
        print(f"\n{'─'*60}")
        print(f"📷 Propuesta {number}/{total}: {proposal.id}")
        print(f"{'─'*60}")
        
        # Show proposal details
        print(f"\n🎨 Prompt usado:")
        print(f"   {proposal.prompt_used[:200]}..." if len(proposal.prompt_used) > 200 else f"   {proposal.prompt_used}")
        
        if proposal.suggested_text:
            print(f"\n📝 Texto sugerido: {proposal.suggested_text}")
        
        print(f"\n💡 Justificación: {proposal.rationale}")
        
        if proposal.image_path and os.path.exists(proposal.image_path):
            print(f"\n🖼️  Imagen guardada en: {proposal.image_path}")
            if self.open_images:
                self._open_image(proposal.image_path)
        elif proposal.image_url:
            print(f"\n🔗 URL de imagen: {proposal.image_url}")
        
        # Get approval status
        print("\n¿Qué decisión tomas para esta propuesta?")
        print("  [1] ✅ Aprobar")
        print("  [2] 🔄 Necesita revisión")
        print("  [3] ❌ Rechazar")
        
        while True:
            choice = input("\nOpción (1/2/3): ").strip()
            if choice in ['1', '2', '3']:
                break
            print("Por favor, ingresa 1, 2 o 3")
        
        status_map = {
            '1': ApprovalStatus.APPROVED,
            '2': ApprovalStatus.NEEDS_REVISION,
            '3': ApprovalStatus.REJECTED
        }
        status = status_map[choice]
        
        # Get additional feedback
        comments = input("\n💬 Comentarios (Enter para omitir): ").strip() or None
        
        revision_instructions = None
        image_feedback = None
        text_feedback = None
        
        if status == ApprovalStatus.NEEDS_REVISION:
            revision_instructions = input("📝 Instrucciones de revisión: ").strip() or None
            image_feedback = input("🖼️  Feedback sobre la imagen (Enter para omitir): ").strip() or None
            text_feedback = input("✏️  Feedback sobre el texto (Enter para omitir): ").strip() or None
        
        # Rating (optional)
        rating = None
        rating_input = input("\n⭐ Rating 1-5 (Enter para omitir): ").strip()
        if rating_input and rating_input.isdigit():
            rating = min(5, max(1, int(rating_input)))
        
        return HumanFeedback(
            proposal_id=proposal.id,
            reviewer=reviewer_name,
            status=status,
            comments=comments,
            revision_instructions=revision_instructions,
            image_feedback=image_feedback,
            text_feedback=text_feedback,
            rating=rating
        )
    
    def _show_review_summary(self, feedbacks: list[HumanFeedback]) -> None:
        """Show a summary of the review."""
        print("\n" + "="*60)
        print("📊 RESUMEN DE REVISIÓN")
        print("="*60)
        
        approved = sum(1 for f in feedbacks if f.status == ApprovalStatus.APPROVED)
        revision = sum(1 for f in feedbacks if f.status == ApprovalStatus.NEEDS_REVISION)
        rejected = sum(1 for f in feedbacks if f.status == ApprovalStatus.REJECTED)
        
        print(f"  ✅ Aprobadas: {approved}")
        print(f"  🔄 Necesitan revisión: {revision}")
        print(f"  ❌ Rechazadas: {rejected}")
        
        if approved > 0:
            approved_ids = [f.proposal_id for f in feedbacks if f.status == ApprovalStatus.APPROVED]
            print(f"\n  IDs aprobados: {', '.join(approved_ids)}")
    
    def _open_image(self, image_path: str) -> None:
        """Open an image with the system default viewer."""
        try:
            import subprocess
            import sys
            
            if sys.platform == 'win32':
                os.startfile(image_path)
            elif sys.platform == 'darwin':
                subprocess.run(['open', image_path])
            else:
                subprocess.run(['xdg-open', image_path])
        except Exception as e:
            print(f"  ⚠️ No se pudo abrir la imagen: {e}")
    
    def select_final_proposal(
        self, 
        approved_proposals: list[ImageProposal]
    ) -> Optional[str]:
        """Let the user select the final proposal from approved ones."""
        if not approved_proposals:
            print("\n⚠️ No hay propuestas aprobadas para seleccionar")
            return None
        
        if len(approved_proposals) == 1:
            print(f"\n✅ Propuesta final seleccionada: {approved_proposals[0].id}")
            return approved_proposals[0].id
        
        print("\n" + "="*60)
        print("🏆 SELECCIÓN FINAL")
        print("="*60)
        print("\nPropuestas aprobadas:")
        
        for i, proposal in enumerate(approved_proposals, 1):
            print(f"  [{i}] {proposal.id}")
        
        while True:
            choice = input("\nSelecciona la propuesta final (número): ").strip()
            if choice.isdigit() and 1 <= int(choice) <= len(approved_proposals):
                selected = approved_proposals[int(choice) - 1]
                print(f"\n✅ Propuesta final: {selected.id}")
                return selected.id
            print("Por favor, ingresa un número válido")
