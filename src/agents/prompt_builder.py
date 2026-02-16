"""Prompt Builder Agent - Generates optimized prompts for image generation."""
from pydantic_ai import Agent
from pydantic import BaseModel, Field
from typing import Optional

from ..models.brief import Brief
from ..models.feedback import HumanFeedback


class GeneratedPrompt(BaseModel):
    """Output model for generated prompts."""
    main_prompt: str = Field(
        ...,
        description="The main prompt for image generation"
    )
    negative_prompt: Optional[str] = Field(
        default=None,
        description="Negative prompt (what to avoid)"
    )
    suggested_text: Optional[str] = Field(
        default=None,
        description="Suggested overlay text for the banner"
    )
    rationale: str = Field(
        ...,
        description="Explanation of the prompt design choices"
    )
    variation_focus: Optional[str] = Field(
        default=None,
        description="What makes this variation unique"
    )


PROMPT_BUILDER_SYSTEM = """Eres un experto en crear prompts para generación de imágenes con DALL-E 3.
Tu objetivo es crear prompts efectivos para banners y stock images FOTORREALISTAS y profesionales.

REGLAS CRÍTICAS PARA FOTORREALISMO:
1. SIEMPRE especificar: "professional photography", "photorealistic", "high quality photograph"
2. Incluir detalles de cámara: "shot with professional camera", "natural lighting", "shallow depth of field"
3. Evitar términos artísticos como: "illustration", "drawing", "artwork", "digital art", "rendered"
4. Especificar textura y detalles: "detailed skin texture", "natural expressions", "realistic lighting"
5. Para personas: "professional portrait photography", "authentic human expressions"

ESTRUCTURA DEL PROMPT:
- Comenzar con: "Professional photograph of..." o "High-quality photorealistic image of..."
- Describir el concepto visual principal con detalles realistas
- Especificar iluminación natural y profesional
- Incluir paleta de colores si se especifica
- Definir composición y espacio para texto
- Agregar detalles técnicos: "sharp focus", "professionally lit", "natural colors"

COMPOSICIÓN PARA LOGOS:
- Si se indica que se añadirá un logo, DEJAR ESPACIO LIMPIO en la posición indicada
- Para logo en esquina: asegurar que esa área tenga fondo simple o difuminado
- No colocar elementos importantes donde irá el logo
- Mencionar en el prompt: "clean area in [position] for logo placement"

EVITAR ABSOLUTAMENTE:
- Términos como: illustration, cartoon, drawing, digital art, 3D render, CGI
- Referencias a estilos artísticos no fotográficos
- Elementos irreales o fantásticos (excepto si el brief lo requiere explícitamente)

PARA REVISIONES:
- Incorporar el feedback específico del revisor
- Mantener los elementos que funcionaron
- Si feedback indica "muy artificial", aumentar énfasis en fotorrealismo"""


class PromptBuilderAgent:
    """Agent that generates optimized prompts for image generation."""
    
    def __init__(self, model: str = "openai:gpt-4o", api_key: str = None):
        # Set API key in environment for PydanticAI
        if api_key:
            import os
            os.environ['OPENAI_API_KEY'] = api_key
            
        self.agent = Agent(
            model=model,
            output_type=GeneratedPrompt,
            system_prompt=PROMPT_BUILDER_SYSTEM
        )
    
    async def generate_prompt(
        self, 
        brief: Brief, 
        variation_number: int = 1,
        previous_feedback: Optional[HumanFeedback] = None
    ) -> GeneratedPrompt:
        """
        Generate a prompt based on the brief.
        
        Args:
            brief: The creative brief
            variation_number: Which variation this is (1, 2, 3, or 4)
            previous_feedback: Feedback from previous iteration (if any)
        """
        user_prompt = self._build_user_prompt(brief, variation_number, previous_feedback)
        
        result = await self.agent.run(user_prompt)
        return result.output
    
    async def generate_multiple_prompts(
        self,
        brief: Brief,
        count: int = 3,
        previous_feedback: Optional[list[HumanFeedback]] = None
    ) -> list[GeneratedPrompt]:
        """Generate multiple prompt variations for a brief."""
        prompts = []
        for i in range(1, count + 1):
            feedback = previous_feedback[i-1] if previous_feedback and len(previous_feedback) >= i else None
            prompt = await self.generate_prompt(brief, i, feedback)
            prompts.append(prompt)
        return prompts
    
    def _build_user_prompt(
        self, 
        brief: Brief, 
        variation_number: int,
        feedback: Optional[HumanFeedback]
    ) -> str:
        """Build the user prompt for the agent."""
        parts = [
            f"# Brief: {brief.title}",
            f"\n## Descripción\n{brief.description}",
            f"\n## Dimensiones: {brief.dimensions}",
            f"## Tipo: {brief.use_case}",
            f"## Variación número: {variation_number} de {brief.num_proposals}",
        ]
        
        # Company/Industry context (NEW)
        if brief.company_context:
            ctx = brief.company_context
            parts.append(f"\n## CONTEXTO DE INDUSTRIA: {ctx.industry}")
            if ctx.industry_description:
                parts.append(f"Descripción: {ctx.industry_description}")
            
            parts.append(f"\n### Estilo visual preferido: {ctx.preferred_visual_style}")
            
            # Typical scenes
            if ctx.typical_scenes:
                parts.append("\n### ESCENAS TÍPICAS DE ESTA INDUSTRIA:")
                for scene in ctx.typical_scenes:
                    parts.append(f"\n**{scene.name}**: {scene.description}")
                    if scene.key_elements:
                        parts.append(f"  Elementos clave: {', '.join(scene.key_elements)}")
                    if scene.people_description:
                        parts.append(f"  Personas: {scene.people_description}")
                    if scene.setting:
                        parts.append(f"  Ambiente: {scene.setting}")
                
                # Scene preference
                if brief.scene_preference:
                    parts.append(f"\n### ESCENA SOLICITADA: {brief.scene_preference}")
                    parts.append("Usar esta escena como base principal para la imagen.")
            
            # Required elements
            if ctx.required_elements:
                parts.append(f"\n### Elementos que deben aparecer: {', '.join(ctx.required_elements)}")
            
            # People guidelines
            if ctx.typical_people:
                parts.append(f"\n### Personas típicas: {', '.join(ctx.typical_people)}")
            if ctx.diversity_requirements:
                parts.append(f"### Diversidad: {ctx.diversity_requirements}")
            
            # Mood and atmosphere
            if ctx.preferred_mood:
                parts.append(f"\n### Atmósfera deseada: {', '.join(ctx.preferred_mood)}")
            if ctx.lighting_style:
                parts.append(f"### Iluminación: {ctx.lighting_style}")
            
            # Forbidden elements
            if ctx.forbidden_elements:
                parts.append(f"\n### EVITAR: {', '.join(ctx.forbidden_elements)}")
            
            # Composition notes
            if ctx.composition_notes:
                parts.append(f"\n### Composición: {ctx.composition_notes}")
        
        if brief.target_audience:
            parts.append(f"\n## Audiencia: {brief.target_audience}")
        
        if brief.tone:
            parts.append(f"## Tono: {brief.tone}")
        
        if brief.key_message:
            parts.append(f"## Mensaje clave: {brief.key_message}")
        
        # Logo information (extracted colors for brand consistency + placement)
        if brief.logo_info:
            if brief.logo_info.dominant_colors:
                logo_colors = brief.logo_info.dominant_colors[:3]
                parts.append(f"\n## COLORES DEL LOGO CORPORATIVO: {', '.join(logo_colors)}")
                parts.append("IMPORTANTE: El banner debe incorporar estos colores del logo para mantener consistencia de marca.")
                if brief.logo_info.color_palette:
                    parts.append(f"Paleta completa del logo: {', '.join(brief.logo_info.color_palette[:5])}")
            
            # Logo placement instructions
            position = brief.logo_info.position
            scale = brief.logo_info.scale_percent
            
            # Translate position to natural language
            position_desc = {
                "top-left": "esquina superior izquierda",
                "top-right": "esquina superior derecha",
                "bottom-left": "esquina inferior izquierda",
                "bottom-right": "esquina inferior derecha",
                "top-center": "centro superior",
                "bottom-center": "centro inferior"
            }.get(position, "esquina superior izquierda")
            
            parts.append(f"\n## 🎯 ESPACIO RESERVADO PARA LOGO:")
            parts.append(f"CRÍTICO: Se añadirá el logo de la empresa en la {position_desc}.")
            parts.append(f"El logo ocupará aproximadamente {scale}% del ancho del banner.")
            parts.append(f"DEBES dejar esa zona LIMPIA: sin elementos importantes, texto, ni caras.")
            parts.append(f"Ideal: fondo difuminado, color sólido suave, o gradiente en esa área.")
            parts.append(f"En el prompt incluir: 'clean uncluttered area in {position} corner for logo overlay'")
        
        # Brand guidelines (still supported for backwards compatibility)
        bg = brief.brand_guidelines
        if bg.primary_colors:
            parts.append(f"\n## Colores primarios: {', '.join(bg.primary_colors)}")
        if bg.secondary_colors:
            parts.append(f"## Colores secundarios: {', '.join(bg.secondary_colors)}")
        if bg.style:
            parts.append(f"## Estilo de marca: {bg.style}")
        if bg.forbidden_elements:
            parts.append(f"## Evitar (marca): {', '.join(bg.forbidden_elements)}")
        
        # Previous feedback for revision
        if feedback:
            parts.append("\n## FEEDBACK ANTERIOR (incorporar en esta versión):")
            if feedback.comments:
                parts.append(f"Comentarios: {feedback.comments}")
            if feedback.revision_instructions:
                parts.append(f"Instrucciones de revisión: {feedback.revision_instructions}")
            if feedback.image_feedback:
                parts.append(f"Feedback de imagen: {feedback.image_feedback}")
            if feedback.brand_issues:
                parts.append(f"Problemas de marca: {feedback.brand_issues}")
        
        parts.append("\n---\nGenera un prompt optimizado para DALL-E 3 que cree esta variación.")
        
        return "\n".join(parts)
