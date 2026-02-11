"""Company and industry context definitions."""
from pydantic import BaseModel, Field
from typing import Optional
from enum import Enum


class IndustryType(str, Enum):
    """Common industry types with predefined contexts."""
    HEALTHCARE = "healthcare"
    FINANCE = "finance"
    TECHNOLOGY = "technology"
    EDUCATION = "education"
    RETAIL = "retail"
    REAL_ESTATE = "real_estate"
    MANUFACTURING = "manufacturing"
    CONSULTING = "consulting"
    HOSPITALITY = "hospitality"
    GENERIC = "generic"


class VisualStyle(str, Enum):
    """Visual style presets."""
    PHOTOREALISTIC = "photorealistic"
    ILLUSTRATION = "illustration"
    MINIMALIST = "minimalist"
    CORPORATE = "corporate"
    MODERN = "modern"
    TRADITIONAL = "traditional"
    CREATIVE = "creative"


class TypicalScene(BaseModel):
    """A typical scene or scenario for this context."""
    name: str = Field(..., description="Name of the scene")
    description: str = Field(..., description="Detailed description of what happens in this scene")
    key_elements: list[str] = Field(
        default_factory=list,
        description="Key visual elements that should appear"
    )
    people_description: Optional[str] = Field(
        default=None,
        description="Description of people typically in this scene"
    )
    setting: Optional[str] = Field(
        default=None,
        description="Physical setting/location"
    )


class CompanyContext(BaseModel):
    """
    Company/Industry context that defines visual identity and typical scenarios.
    This can be saved and reused across multiple briefs.
    """
    id: str = Field(..., description="Unique identifier for this context")
    company_name: Optional[str] = Field(
        default=None,
        description="Company name (optional, for internal use)"
    )
    industry: IndustryType = Field(
        ...,
        description="Industry type"
    )
    industry_description: Optional[str] = Field(
        default=None,
        description="Specific description of the industry/business"
    )
    
    # Visual identity
    preferred_visual_style: VisualStyle = Field(
        default=VisualStyle.PHOTOREALISTIC,
        description="Preferred visual style for images"
    )
    color_palette: list[str] = Field(
        default_factory=list,
        description="Brand color palette in hex format"
    )
    
    # Context-specific elements
    typical_scenes: list[TypicalScene] = Field(
        default_factory=list,
        description="Typical scenes/scenarios for this context"
    )
    required_elements: list[str] = Field(
        default_factory=list,
        description="Elements that should frequently appear (e.g., 'stethoscope', 'laptop')"
    )
    forbidden_elements: list[str] = Field(
        default_factory=list,
        description="Elements to avoid"
    )
    
    # People/demographics
    typical_people: list[str] = Field(
        default_factory=list,
        description="Types of people typically featured (e.g., 'doctor', 'patient', 'executive')"
    )
    diversity_requirements: Optional[str] = Field(
        default=None,
        description="Diversity and inclusion guidelines for people in images"
    )
    
    # Atmosphere/mood
    preferred_mood: list[str] = Field(
        default_factory=list,
        description="Preferred moods/atmospheres (e.g., 'professional', 'warm', 'innovative')"
    )
    lighting_style: Optional[str] = Field(
        default=None,
        description="Preferred lighting (e.g., 'natural light', 'soft', 'bright')"
    )
    
    # Technical preferences
    composition_notes: Optional[str] = Field(
        default=None,
        description="Notes about composition (e.g., 'leave space for text on left')"
    )
    
    class Config:
        use_enum_values = True


# Predefined industry contexts
HEALTHCARE_CONTEXT = CompanyContext(
    id="healthcare-default",
    industry=IndustryType.HEALTHCARE,
    industry_description="Servicios de salud - clínicas y hospitales",
    preferred_visual_style=VisualStyle.PHOTOREALISTIC,
    typical_scenes=[
        TypicalScene(
            name="Consulta médica",
            description="Médico revisando reportes o examinando paciente",
            key_elements=["estetoscopio", "bata blanca", "tablet o computadora", "reporte médico"],
            people_description="Médico profesional (30-50 años) y paciente",
            setting="Consultorio médico moderno, limpio, con luz natural"
        ),
        TypicalScene(
            name="Equipo médico",
            description="Equipo de profesionales de salud colaborando",
            key_elements=["batas médicas", "tecnología médica", "ambiente hospitalario"],
            people_description="Grupo diverso de profesionales de salud",
            setting="Hospital o clínica moderna"
        ),
        TypicalScene(
            name="Atención al paciente",
            description="Profesional de salud interactuando amablemente con paciente",
            key_elements=["sonrisas", "gestos de cuidado", "ambiente acogedor"],
            people_description="Profesional de salud y paciente en conversación empática",
            setting="Sala de consulta cálida y profesional"
        )
    ],
    required_elements=["profesionalismo", "limpieza", "tecnología moderna", "calidez humana"],
    forbidden_elements=["sangre", "elementos gráficos", "escenas de emergencia", "dolor"],
    typical_people=["médico", "enfermera", "paciente", "personal administrativo"],
    diversity_requirements="Representar diversidad etaria y de género. Profesionalismo ante todo.",
    preferred_mood=["profesional", "cálido", "confiable", "esperanzador"],
    lighting_style="Luz natural suave, ambiente luminoso pero no deslumbrante",
    composition_notes="Espacio para texto en tercio superior o lateral. Evitar clutter visual."
)

FINANCE_CONTEXT = CompanyContext(
    id="finance-default",
    industry=IndustryType.FINANCE,
    industry_description="Servicios financieros - AFP, seguros, banca",
    preferred_visual_style=VisualStyle.CORPORATE,
    typical_scenes=[
        TypicalScene(
            name="Asesoría financiera",
            description="Asesor explicando reporte financiero a cliente",
            key_elements=["laptop", "documentos", "gráficos", "ambiente profesional"],
            people_description="Asesor financiero profesional y cliente",
            setting="Oficina moderna, ordenada, con vista o ambiente corporativo"
        ),
        TypicalScene(
            name="Planificación de futuro",
            description="Personas visualizando su futuro financiero",
            key_elements=["elementos de crecimiento", "futuro", "seguridad"],
            people_description="Individuos o familias pensando en su futuro",
            setting="Ambiente inspirador, limpio, moderno"
        )
    ],
    required_elements=["profesionalismo", "confianza", "crecimiento", "estabilidad"],
    forbidden_elements=["dinero en efectivo excesivo", "lujo ostentoso", "elementos infantiles"],
    typical_people=["ejecutivo", "asesor financiero", "cliente", "familia"],
    diversity_requirements="Representar diferentes edades y perfiles económicos",
    preferred_mood=["profesional", "confiable", "aspiracional", "seguro"],
    lighting_style="Iluminación corporativa, clara y profesional",
    composition_notes="Composición equilibrada, espacio para métricas y texto"
)

TECH_CONTEXT = CompanyContext(
    id="tech-default",
    industry=IndustryType.TECHNOLOGY,
    industry_description="Tecnología e innovación",
    preferred_visual_style=VisualStyle.MODERN,
    typical_scenes=[
        TypicalScene(
            name="Colaboración digital",
            description="Equipo trabajando con tecnología",
            key_elements=["laptops", "pantallas", "ambiente moderno", "colaboración"],
            people_description="Profesionales jóvenes y diversos trabajando juntos",
            setting="Oficina moderna, espacio abierto, tecnología visible"
        ),
        TypicalScene(
            name="Innovación",
            description="Desarrollo de soluciones tecnológicas",
            key_elements=["código", "interfaces", "diseño", "creatividad"],
            people_description="Desarrolladores, diseñadores, innovadores",
            setting="Espacio de trabajo creativo y moderno"
        )
    ],
    required_elements=["tecnología", "innovación", "modernidad", "colaboración"],
    forbidden_elements=["tecnología obsoleta", "ambientes anticuados"],
    typical_people=["desarrollador", "diseñador", "product manager", "startup founder"],
    preferred_mood=["innovador", "dinámico", "creativo", "futuro"],
    lighting_style="Iluminación moderna, puede incluir luz azulada de pantallas",
    composition_notes="Composición dinámica, puede ser más creativa"
)


def get_industry_context(industry: IndustryType) -> CompanyContext:
    """Get predefined context for an industry."""
    contexts = {
        IndustryType.HEALTHCARE: HEALTHCARE_CONTEXT,
        IndustryType.FINANCE: FINANCE_CONTEXT,
        IndustryType.TECHNOLOGY: TECH_CONTEXT,
    }
    return contexts.get(industry, CompanyContext(
        id="generic",
        industry=IndustryType.GENERIC,
        preferred_visual_style=VisualStyle.PHOTOREALISTIC
    ))
