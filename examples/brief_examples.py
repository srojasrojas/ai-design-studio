"""
Examples of briefs using company contexts for different industries.
"""
from src.models.brief import Brief, BrandGuidelines
from src.models.company_context import (
    CompanyContext, 
    IndustryType, 
    TypicalScene,
    get_industry_context
)


# Ejemplo 1: Clínica de salud
def create_healthcare_brief() -> Brief:
    """Create a brief for a healthcare/clinic banner."""
    healthcare_context = get_industry_context(IndustryType.HEALTHCARE)
    
    # Puedes personalizar el contexto
    healthcare_context.company_name = "Clínica Santa María"
    healthcare_context.color_palette = ["#0066CC", "#00A859", "#FFFFFF"]
    
    return Brief(
        id="clinica-cardio-001",
        title="Banner Servicios de Cardiología",
        description="""
        Banner para promocionar los nuevos servicios de cardiología de la clínica.
        Debe transmitir profesionalismo, tecnología de punta y calidez humana.
        Queremos mostrar la relación médico-paciente y confianza.
        """,
        company_context=healthcare_context,
        scene_preference="Consulta médica",  # Referencia a una escena típica
        target_audience="Pacientes potenciales de 40+ años preocupados por salud cardiovascular",
        dimensions="1200x628",
        use_case="banner",
        tone="profesional y acogedor",
        key_message="Tu salud cardiovascular en manos expertas",
        brand_guidelines=BrandGuidelines(
            primary_colors=["#0066CC", "#00A859"],
            style="moderno y profesional"
        ),
        num_proposals=3
    )


# Ejemplo 2: Institución financiera (AFP)
def create_finance_brief() -> Brief:
    """Create a brief for a financial institution."""
    finance_context = get_industry_context(IndustryType.FINANCE)
    finance_context.company_name = "AFP Provida"
    
    return Brief(
        id="afp-retiro-001",
        title="Banner Planificación de Retiro",
        description="""
        Banner educativo sobre planificación de retiro y ahorro previsional.
        Debe inspirar confianza y mostrar un futuro seguro y tranquilo.
        Queremos que las personas vean el valor de planificar con anticipación.
        """,
        company_context=finance_context,
        scene_preference="Asesoría financiera",
        target_audience="Trabajadores de 35-55 años planificando su futuro",
        dimensions="1200x628",
        use_case="banner",
        tone="confiable y aspiracional",
        key_message="Planifica hoy el futuro que mereces",
        brand_guidelines=BrandGuidelines(
            primary_colors=["#003D7A", "#00A651"],
            secondary_colors=["#FFB81C"],
            style="corporativo moderno"
        ),
        num_proposals=3
    )


# Ejemplo 3: Contexto personalizado para una empresa específica
def create_custom_clinic_brief() -> Brief:
    """Create a brief with a fully customized company context."""
    
    # Crear contexto completamente personalizado
    custom_context = CompanyContext(
        id="clinica-dental-norte",
        company_name="Clínica Dental del Norte",
        industry=IndustryType.HEALTHCARE,
        industry_description="Clínica dental especializada en tratamientos estéticos",
        preferred_visual_style="photorealistic",
        color_palette=["#00B4D8", "#FFFFFF", "#E8F4F8"],
        typical_scenes=[
            TypicalScene(
                name="Consulta dental",
                description="Dentista mostrando resultados de tratamiento a paciente sonriente",
                key_elements=[
                    "sillón dental moderno",
                    "pantalla con radiografías o imágenes",
                    "instrumental dental (no invasivo)",
                    "sonrisas",
                    "luz natural"
                ],
                people_description="Dentista profesional (30-45 años) en uniforme blanco, paciente relajado y sonriente",
                setting="Consultorio dental moderno, limpio, con tonos claros y luz natural suave"
            ),
            TypicalScene(
                name="Resultado de tratamiento",
                description="Paciente satisfecho mostrando su nueva sonrisa",
                key_elements=["sonrisa perfecta", "confianza", "felicidad"],
                people_description="Paciente (25-50 años) sonriendo con confianza",
                setting="Fondo limpio y luminoso"
            )
        ],
        required_elements=[
            "sonrisas naturales",
            "limpieza",
            "tecnología moderna",
            "profesionalismo",
            "ambiente acogedor"
        ],
        forbidden_elements=[
            "sangre",
            "procedimientos invasivos",
            "herramientas intimidantes",
            "expresiones de dolor o miedo",
            "colores fuertes o agresivos"
        ],
        typical_people=["dentista", "paciente satisfecho", "asistente dental"],
        diversity_requirements="Mostrar diversidad de edades (25-60 años). Sonrisas genuinas y naturales.",
        preferred_mood=["acogedor", "profesional", "confiable", "amigable"],
        lighting_style="Luz natural y suave, evitar sombras duras. Ambiente luminoso pero no deslumbrante.",
        composition_notes="Dejar espacio en tercio superior o lateral para texto. Foco en las sonrisas y interacción."
    )
    
    return Brief(
        id="dental-blanqueamiento-001",
        title="Banner Blanqueamiento Dental Premium",
        description="""
        Banner promocional para el servicio de blanqueamiento dental premium.
        Debe mostrar resultados naturales y generar confianza en el procedimiento.
        Queremos que se vea profesional pero no clínico/frío.
        """,
        company_context=custom_context,
        scene_preference="Resultado de tratamiento",
        target_audience="Personas 25-50 años interesadas en mejorar su sonrisa",
        dimensions="1200x628",
        use_case="banner",
        tone="amigable y profesional",
        key_message="Sonríe con confianza",
        brand_guidelines=BrandGuidelines(
            primary_colors=["#00B4D8", "#FFFFFF"],
            secondary_colors=["#90E0EF"],
            style="moderno y acogedor"
        ),
        num_proposals=3
    )


# Ejemplo 4: Tech startup
def create_tech_brief() -> Brief:
    """Create a brief for a tech company."""
    tech_context = get_industry_context(IndustryType.TECHNOLOGY)
    tech_context.company_name = "InnovaLab"
    
    return Brief(
        id="tech-product-launch-001",
        title="Banner Lanzamiento Plataforma SaaS",
        description="""
        Banner para el lanzamiento de nueva plataforma SaaS de gestión de proyectos.
        Debe transmitir innovación, facilidad de uso y colaboración en equipo.
        Queremos mostrar equipos modernos trabajando de forma eficiente.
        """,
        company_context=tech_context,
        scene_preference="Colaboración digital",
        target_audience="Product managers y equipos de desarrollo",
        dimensions="1200x628",
        use_case="banner",
        tone="innovador y dinámico",
        key_message="Gestión de proyectos sin fricción",
        brand_guidelines=BrandGuidelines(
            primary_colors=["#6366F1", "#8B5CF6"],
            secondary_colors=["#EC4899"],
            style="moderno y vibrante"
        ),
        num_proposals=3
    )


if __name__ == "__main__":
    # Ejemplo de uso
    import json
    
    print("=== Ejemplo 1: Clínica de Cardiología ===")
    brief1 = create_healthcare_brief()
    print(json.dumps(brief1.model_dump(mode='json'), indent=2, ensure_ascii=False))
    
    print("\n=== Ejemplo 2: AFP ===")
    brief2 = create_finance_brief()
    print(f"Título: {brief2.title}")
    print(f"Escena: {brief2.scene_preference}")
    print(f"Industria: {brief2.company_context.industry}")
    
    print("\n=== Ejemplo 3: Clínica Dental Personalizada ===")
    brief3 = create_custom_clinic_brief()
    print(f"Título: {brief3.title}")
    print(f"Escenas disponibles: {[s.name for s in brief3.company_context.typical_scenes]}")
