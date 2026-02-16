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
from ..models.image_model_config import ImageModelConfig, get_model_config
from ..utils.logo_processor import LogoProcessor
from .prompt_builder import PromptBuilderAgent, GeneratedPrompt


class ImageGeneratorAgent:
    """
    Agent that generates images based on briefs.
    Uses PromptBuilderAgent for prompt creation and OpenAI for image generation.
    Supports multiple image models with automatic capability detection.
    """
    
    def __init__(
        self,
        api_key: str,
        model: str = "gpt-4o",
        image_model: str = "dall-e-3",
        output_dir: str = "output/images",
        model_config: Optional[ImageModelConfig] = None
    ):
        self.client = AsyncOpenAI(api_key=api_key)
        self.image_model = image_model
        self.output_dir = output_dir
        self.prompt_builder = PromptBuilderAgent(
            model=f"openai:{model}",
            api_key=api_key
        )
        
        # Get model configuration (use provided or lookup from registry)
        self.model_config = model_config or get_model_config(image_model)
        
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
        
        # Build generation parameters from model config
        gen_params = self.model_config.get_generation_params(
            size=brief.dimensions,
            quality=self.model_config.default_quality
        )
        
        try:
            # Generate image using OpenAI
            response = await self.client.images.generate(
                model=self.image_model,
                prompt=generated_prompt.main_prompt,
                n=1,
                **gen_params
            )
            
            image_data = response.data[0]
            
            # DEBUG: Print response structure
            print(f"\n🔍 DEBUG - API Response for {proposal_id}:")
            print(f"   Model: {self.image_model}")
            print(f"   Gen params: {gen_params}")
            print(f"   Has 'url': {hasattr(image_data, 'url')}")
            print(f"   Has 'b64_json': {hasattr(image_data, 'b64_json')}")
            if hasattr(image_data, 'url'):
                print(f"   URL value: {image_data.url}")
            if hasattr(image_data, 'b64_json'):
                b64_present = image_data.b64_json is not None and len(str(image_data.b64_json)) > 0
                print(f"   B64_json: {'<present>' if b64_present else '<empty>'}")
            if hasattr(image_data, 'revised_prompt') and image_data.revised_prompt:
                print(f"   Revised prompt: {image_data.revised_prompt[:100]}...")
            print()
            
            # Handle response based on format (URL or base64)
            # Auto-detect format: if URL is None, use b64_json
            actual_format = "b64_json" if getattr(image_data, 'url', None) is None else "url"
            
            image_path = await self._save_image_from_response(
                image_data=image_data,
                proposal_id=proposal_id,
                response_format=actual_format
            )
            
            # Compose logo onto banner if logo info is provided
            image_path_with_logo = None
            if brief.logo_info and image_path:
                try:
                    image_path_with_logo = self._compose_logo_on_image(
                        banner_path=image_path,
                        brief=brief
                    )
                    print(f"   🎨 Logo añadido: {image_path_with_logo}")
                except Exception as logo_error:
                    print(f"   ⚠️ No se pudo añadir logo: {logo_error}")
            
            # Get image URL if available (for reference)
            image_url = getattr(image_data, 'url', None)
            
            # Get revised_prompt only if model supports it
            revised_prompt = None
            if self.model_config.has_revised_prompt:
                revised_prompt = getattr(image_data, 'revised_prompt', None)
            
            return ImageProposal(
                id=proposal_id,
                brief_id=brief.id,
                version=iteration,
                prompt_used=generated_prompt.main_prompt,
                negative_prompt=generated_prompt.negative_prompt,
                image_url=image_url,
                image_path=image_path,
                image_path_with_logo=image_path_with_logo,
                suggested_text=generated_prompt.suggested_text,
                rationale=generated_prompt.rationale,
                status=ProposalStatus.PENDING,
                model_used=self.image_model,
                generation_params={
                    **gen_params,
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
    
    async def _save_image_from_response(
        self,
        image_data,
        proposal_id: str,
        response_format: str
    ) -> str:
        """
        Save image from API response, handling both URL and base64 formats.
        
        Args:
            image_data: Response data object from OpenAI
            proposal_id: ID for naming the file
            response_format: "url" or "b64_json"
            
        Returns:
            Path to saved image file
        """
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{proposal_id}_{timestamp}.png"
        filepath = os.path.join(self.output_dir, filename)
        
        if response_format == "b64_json":
            # Decode base64 and save directly
            b64_data = getattr(image_data, 'b64_json', None)
            if b64_data:
                image_bytes = base64.b64decode(b64_data)
                with open(filepath, 'wb') as f:
                    f.write(image_bytes)
            else:
                raise ValueError("Expected b64_json but not found in response")
        else:
            # Download from URL
            image_url = getattr(image_data, 'url', None)
            if image_url:
                await self._download_image(image_url, filepath)
            else:
                raise ValueError("Expected URL but not found in response")
        
        return filepath
    
    async def _download_image(self, image_url: str, filepath: str) -> None:
        """Download an image from URL and save to file."""
        async with httpx.AsyncClient() as client:
            response = await client.get(image_url)
            response.raise_for_status()
            
            # Detect format from content-type if possible, default to PNG
            content_type = response.headers.get('content-type', 'image/png')
            
            with open(filepath, 'wb') as f:
                f.write(response.content)
    
    async def _save_image(self, image_url: str, proposal_id: str) -> str:
        """
        Download and save an image from URL.
        Kept for backwards compatibility.
        """
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{proposal_id}_{timestamp}.png"
        filepath = os.path.join(self.output_dir, filename)
        
        await self._download_image(image_url, filepath)
        return filepath
    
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
    
    def _compose_logo_on_image(self, banner_path: str, brief: Brief) -> Optional[str]:
        """
        Compose the company logo onto the generated banner.
        
        Args:
            banner_path: Path to the generated banner image
            brief: Brief containing logo_info with placement settings
            
        Returns:
            Path to the banner with logo, or None if failed
        """
        if not brief.logo_info:
            return None
        
        # Use processed logo if available, otherwise original
        logo_path = brief.logo_info.processed_path or brief.logo_info.original_path
        
        if not logo_path or not os.path.exists(logo_path):
            print(f"   ⚠️ Logo no encontrado: {logo_path}")
            return None
        
        # Initialize logo processor
        processor = LogoProcessor(output_dir=self.output_dir)
        
        # Compose logo onto banner
        output_path = processor.compose_logo_on_banner(
            banner_path=banner_path,
            logo_path=logo_path,
            position=brief.logo_info.position,
            scale_percent=brief.logo_info.scale_percent,
            margin_percent=brief.logo_info.margin_percent
        )
        
        return output_path
