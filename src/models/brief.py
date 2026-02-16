"""Brief model - Input from user describing what they need."""
from pydantic import BaseModel, Field
from typing import Optional, Literal
from datetime import datetime

from .company_context import CompanyContext


# Logo placement positions
LogoPosition = Literal[
    "top-left", "top-right", "bottom-left", "bottom-right", 
    "top-center", "bottom-center"
]


class LogoInfo(BaseModel):
    """Information about a company logo for banner integration."""
    original_path: str = Field(
        ...,
        description="Original path to the logo file"
    )
    processed_path: Optional[str] = Field(
        default=None,
        description="Path to processed logo (with background removed, etc.)"
    )
    dominant_colors: list[str] = Field(
        default_factory=list,
        description="Dominant colors extracted from the logo (hex format)"
    )
    color_palette: list[str] = Field(
        default_factory=list,
        description="Full color palette from the logo"
    )
    has_transparency: bool = Field(
        default=False,
        description="Whether the logo has transparency"
    )
    width: int = Field(default=0, description="Logo width in pixels")
    height: int = Field(default=0, description="Logo height in pixels")
    
    # Placement options for banner composition
    position: LogoPosition = Field(
        default="top-left",
        description="Where to place the logo on the banner"
    )
    scale_percent: int = Field(
        default=15,
        ge=5,
        le=40,
        description="Logo size as percentage of banner width (5-40%)"
    )
    margin_percent: int = Field(
        default=3,
        ge=1,
        le=10,
        description="Margin from edges as percentage of banner dimensions"
    )


class BrandGuidelines(BaseModel):
    """Brand guidelines to maintain consistency."""
    primary_colors: list[str] = Field(
        default_factory=list,
        description="Primary brand colors in hex format (e.g., #FF5733)"
    )
    secondary_colors: list[str] = Field(
        default_factory=list,
        description="Secondary brand colors in hex format"
    )
    style: Optional[str] = Field(
        default=None,
        description="Visual style (e.g., 'moderno', 'corporativo', 'minimalista')"
    )
    forbidden_elements: list[str] = Field(
        default_factory=list,
        description="Elements to avoid in the design"
    )
    reference_urls: list[str] = Field(
        default_factory=list,
        description="Reference images or websites for style guidance"
    )


class Brief(BaseModel):
    """
    Brief: Initial input describing what the user needs.
    This is step 1 of the workflow.
    """
    id: str = Field(
        ..., 
        description="Unique identifier for this brief"
    )
    title: str = Field(
        ..., 
        description="Short title for the banner request"
    )
    description: str = Field(
        ..., 
        description="Detailed description of what the banner should communicate"
    )
    
    # NEW: Company/Industry context
    company_context: Optional[CompanyContext] = Field(
        default=None,
        description="Company/industry context defining typical scenes and visual identity"
    )
    scene_preference: Optional[str] = Field(
        default=None,
        description="Which typical scene to use (references company_context.typical_scenes)"
    )
    
    # Logo information (populated by --logo argument)
    logo_info: Optional[LogoInfo] = Field(
        default=None,
        description="Company logo information for brand consistency"
    )
    
    target_audience: Optional[str] = Field(
        default=None,
        description="Who is the target audience for this banner"
    )
    dimensions: str = Field(
        default="1200x628",
        description="Banner dimensions in format WxH (e.g., 1200x628)"
    )
    use_case: str = Field(
        default="banner",
        description="Type of image (banner, hero, thumbnail, social)"
    )
    tone: Optional[str] = Field(
        default=None,
        description="Desired tone (e.g., 'profesional', 'amigable', 'urgente')"
    )
    key_message: Optional[str] = Field(
        default=None,
        description="Main message or CTA for the banner"
    )
    brand_guidelines: BrandGuidelines = Field(
        default_factory=BrandGuidelines,
        description="Brand guidelines to follow"
    )
    num_proposals: int = Field(
        default=3,
        ge=2,
        le=4,
        description="Number of proposals to generate (2-4)"
    )
    created_at: datetime = Field(
        default_factory=datetime.now,
        description="When the brief was created"
    )
    created_by: Optional[str] = Field(
        default=None,
        description="User who created the brief"
    )

    class Config:
        json_schema_extra = {
            "example": {
                "id": "brief-001",
                "title": "Banner Servicios Cardiología",
                "description": "Banner promocional para nuevos servicios de cardiología. Destacar profesionalismo y tecnología de punta.",
                "scene_preference": "Consulta médica",
                "target_audience": "Pacientes potenciales 40+ años",
                "dimensions": "1200x628",
                "use_case": "banner",
                "tone": "profesional y acogedor",
                "key_message": "Tu salud cardiovascular en manos expertas",
                "num_proposals": 3
            }
        }
