"""Image Generator Agent - Orchestrates image generation using OpenAI."""
import base64
import os
from datetime import datetime
from typing import Optional
import httpx
from openai import AsyncOpenAI

from ..models.brief import Brief
from ..models.proposal import ImageProposal, ProposalSet, ProposalStatus
from ..models.feedback import HumanFeedback
from .prompt_builder import PromptBuilderAgent, GeneratedPrompt


class ImageGeneratorAgent:
    """
    Agent that generates images based on briefs.
    Uses PromptBuilderAgent for prompt creation and OpenAI for image generation.
    """
    
    def __init__(
        self,
        api_key: str,
        model: str = "gpt-4o",
        image_model: str = "dall-e-3",
        output_dir: str = "output/images"
    ):
        self.client = AsyncOpenAI(api_key=api_key)
        self.image_model = image_model
        self.output_dir = output_dir
        self.prompt_builder = PromptBuilderAgent(
            model=f"openai:{model}",
            api_key=api_key
        )
        
        # Ensure output directory exists
        os.makedirs(output_dir, exist_ok=True)
    
    async def generate_proposals(
        self,
        brief: Brief,
        iteration: int = 1,
        previous_feedback: Optional[list[HumanFeedback]] = None
    ) -> ProposalSet:
        """
        Generate a set of image proposals based on a brief.
        
        Args:
            brief: The creative brief
            iteration: Current iteration number
            previous_feedback: Feedback from previous iteration (for revisions)
            
        Returns:
            ProposalSet containing all generated proposals
        """
        proposals = []
        
        # Generate prompts for each variation
        prompts = await self.prompt_builder.generate_multiple_prompts(
            brief=brief,
            count=brief.num_proposals,
            previous_feedback=previous_feedback
        )
        
        # Generate images for each prompt
        for i, generated_prompt in enumerate(prompts, 1):
            proposal = await self._generate_single_proposal(
                brief=brief,
                generated_prompt=generated_prompt,
                proposal_number=i,
                iteration=iteration
            )
            proposals.append(proposal)
        
        return ProposalSet(
            brief_id=brief.id,
            proposals=proposals,
            iteration=iteration
        )
    
    async def _generate_single_proposal(
        self,
        brief: Brief,
        generated_prompt: GeneratedPrompt,
        proposal_number: int,
        iteration: int
    ) -> ImageProposal:
        """Generate a single image proposal."""
        proposal_id = f"{brief.id}-iter{iteration}-prop{proposal_number}"
        
        # Map brief dimensions to DALL-E 3 supported sizes
        size = self._map_dimensions(brief.dimensions)
        
        try:
            # Generate image using OpenAI
            response = await self.client.images.generate(
                model=self.image_model,
                prompt=generated_prompt.main_prompt,
                size=size,
                quality="hd",
                n=1,
                response_format="url"
            )
            
            image_url = response.data[0].url
            revised_prompt = response.data[0].revised_prompt
            
            # Download and save the image
            image_path = await self._save_image(image_url, proposal_id)
            
            return ImageProposal(
                id=proposal_id,
                brief_id=brief.id,
                version=iteration,
                prompt_used=generated_prompt.main_prompt,
                negative_prompt=generated_prompt.negative_prompt,
                image_url=image_url,
                image_path=image_path,
                suggested_text=generated_prompt.suggested_text,
                rationale=generated_prompt.rationale,
                status=ProposalStatus.PENDING,
                model_used=self.image_model,
                generation_params={
                    "size": size,
                    "quality": "standard",
                    "revised_prompt": revised_prompt,
                    "variation_focus": generated_prompt.variation_focus
                }
            )
            
        except Exception as e:
            # Return a proposal with error info
            return ImageProposal(
                id=proposal_id,
                brief_id=brief.id,
                version=iteration,
                prompt_used=generated_prompt.main_prompt,
                rationale=f"Error generating image: {str(e)}",
                status=ProposalStatus.REJECTED,
                model_used=self.image_model,
                generation_params={"error": str(e)}
            )
    
    async def _save_image(self, image_url: str, proposal_id: str) -> str:
        """Download and save an image from URL."""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{proposal_id}_{timestamp}.png"
        filepath = os.path.join(self.output_dir, filename)
        
        async with httpx.AsyncClient() as client:
            response = await client.get(image_url)
            response.raise_for_status()
            
            with open(filepath, 'wb') as f:
                f.write(response.content)
        
        return filepath
    
    def _map_dimensions(self, dimensions: str) -> str:
        """Map requested dimensions to DALL-E 3 supported sizes."""
        # DALL-E 3 supports: 1024x1024, 1792x1024, 1024x1792
        try:
            w, h = map(int, dimensions.lower().split('x'))
            aspect_ratio = w / h
            
            if aspect_ratio > 1.3:  # Landscape
                return "1792x1024"
            elif aspect_ratio < 0.77:  # Portrait
                return "1024x1792"
            else:  # Square-ish
                return "1024x1024"
        except:
            return "1024x1024"
    
    async def regenerate_from_feedback(
        self,
        brief: Brief,
        original_proposal: ImageProposal,
        feedback: HumanFeedback
    ) -> ImageProposal:
        """Regenerate a single proposal based on specific feedback."""
        # Generate new prompt incorporating feedback
        new_prompt = await self.prompt_builder.generate_prompt(
            brief=brief,
            variation_number=1,
            previous_feedback=feedback
        )
        
        # Generate new proposal with incremented version
        new_proposal = await self._generate_single_proposal(
            brief=brief,
            generated_prompt=new_prompt,
            proposal_number=int(original_proposal.id.split('prop')[-1]),
            iteration=original_proposal.version + 1
        )
        
        return new_proposal
