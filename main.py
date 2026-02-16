"""
AI Design - Banner Generation with Human-in-the-Loop

Main entry point for the banner generation workflow.
"""
import asyncio
import argparse
import os
import sys

# Add src to path for imports
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from src.config import Settings, load_settings_from_config
from src.models.brief import Brief, BrandGuidelines, LogoInfo
from src.models.company_context import CompanyContext, IndustryType, get_industry_context
from src.models.feedback import ApprovalStatus
from src.workflow.orchestrator import WorkflowOrchestrator
from src.workflow.review_interface import ReviewInterface
from src.utils.logo_processor import LogoProcessor, LogoAnalysis


async def run_workflow(settings: Settings, brief: Brief, reviewer_name: str = "reviewer"):
    """
    Run the complete workflow: Brief → Generate → Review → Iterate → Finalize
    """
    # Initialize components
    orchestrator = WorkflowOrchestrator(settings)
    review_ui = ReviewInterface(open_images=True)
    
    print("\n" + "🚀 "*20)
    print("    AI DESIGN - GENERACIÓN DE BANNERS CON IA")
    print("🚀 "*20)
    
    # Step 1: Start session
    print(f"\n📋 Iniciando sesión para: {brief.title}")
    session = await orchestrator.start_session(brief)
    print(f"   Session ID: {session.id}")
    
    # Main workflow loop
    max_iterations = settings.max_iterations
    iteration = 0
    
    while iteration < max_iterations:
        iteration += 1
        print(f"\n{'='*60}")
        print(f"🔄 ITERACIÓN {iteration}")
        print(f"{'='*60}")
        
        # Step 2: Generate proposals
        print(f"\n🎨 Generando {brief.num_proposals} propuestas...")
        session = await orchestrator.generate_proposals(session)
        
        if not session.latest_proposals:
            print("❌ Error: No se generaron propuestas")
            break
        
        print(f"✅ Se generaron {len(session.latest_proposals.proposals)} propuestas")
        
        # Show generated proposals summary
        for i, prop in enumerate(session.latest_proposals.proposals, 1):
            status_icon = "✅" if prop.image_path else "❌"
            print(f"   {status_icon} Propuesta {i}: {prop.id}")
        
        # Step 3: Human review
        print("\n👤 Iniciando revisión humana...")
        feedbacks = review_ui.review_proposals(session.latest_proposals, reviewer_name)
        
        # Find if any was approved
        approved_ids = [f.proposal_id for f in feedbacks if f.status == ApprovalStatus.APPROVED]
        selected_id = None
        
        if approved_ids:
            # Get approved proposals
            approved_proposals = [
                p for p in session.latest_proposals.proposals 
                if p.id in approved_ids
            ]
            selected_id = review_ui.select_final_proposal(approved_proposals)
        
        # Submit review
        session = orchestrator.submit_review(
            session=session,
            feedbacks=feedbacks,
            selected_proposal_id=selected_id
        )
        
        # Check if we're done
        if selected_id:
            print(f"\n🎉 ¡Propuesta aprobada! ID: {selected_id}")
            session = orchestrator.finalize_session(session, selected_id)
            break
        
        # Check if we need to iterate
        needs_revision = any(f.status == ApprovalStatus.NEEDS_REVISION for f in feedbacks)
        
        if not needs_revision:
            print("\n❌ Todas las propuestas fueron rechazadas sin solicitar revisión.")
            cont = input("¿Deseas generar nuevas propuestas? (s/n): ").strip().lower()
            if cont != 's':
                print("Sesión cancelada.")
                break
        
        print(f"\n🔄 Preparando siguiente iteración con feedback incorporado...")
    
    # Final summary
    print("\n" + "="*60)
    print("📊 RESUMEN FINAL")
    print("="*60)
    summary = orchestrator.get_session_status(session)
    for key, value in summary.items():
        print(f"   {key}: {value}")
    
    if session.final_proposal:
        print(f"\n🏆 PROPUESTA FINAL:")
        print(f"   ID: {session.final_proposal.id}")
        print(f"   Imagen: {session.final_proposal.image_path}")
        print(f"   Texto sugerido: {session.final_proposal.suggested_text}")
    
    return session


def load_brief_from_json(filepath: str) -> Brief:
    """Load a brief from a JSON file."""
    import json
    
    with open(filepath, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    return Brief.model_validate(data)


def process_logo_for_brief(
    logo_path: str, 
    brief: Brief,
    position: str = "top-left",
    scale_percent: int = 15
) -> Brief:
    """
    Process a company logo and add its information to the brief.
    
    Args:
        logo_path: Path to the logo image file
        brief: The brief to update with logo information
        position: Where to place the logo on the banner
        scale_percent: Logo size as percentage of banner width
        
    Returns:
        Updated brief with logo_info populated
    """
    print(f"\n🎨 Procesando logo: {logo_path}")
    
    # Initialize logo processor
    processor = LogoProcessor(output_dir="output/logos")
    
    # Analyze and optionally process the logo
    analysis = processor.process_logo(
        logo_path=logo_path,
        remove_background=None,  # Auto-detect
        enhance_quality=None     # Auto-detect
    )
    
    # Print analysis results
    print(f"   📐 Dimensiones: {analysis.width}x{analysis.height}")
    print(f"   📁 Formato: {analysis.format}")
    print(f"   🔲 Transparencia: {'Sí' if analysis.has_transparency else 'No'}")
    
    if analysis.dominant_colors:
        print(f"   🎨 Colores dominantes: {', '.join(analysis.dominant_colors[:3])}")
    
    if analysis.color_palette:
        print(f"   🎨 Paleta completa: {', '.join(analysis.color_palette)}")
    
    # Print recommendations
    if analysis.recommendations:
        print("\n   📋 Recomendaciones:")
        for rec in analysis.recommendations:
            print(f"      {rec}")
    
    if analysis.processed_path:
        print(f"\n   ✅ Logo procesado guardado en: {analysis.processed_path}")
    
    # Translate position for display
    position_names = {
        "top-left": "esquina superior izquierda",
        "top-right": "esquina superior derecha", 
        "bottom-left": "esquina inferior izquierda",
        "bottom-right": "esquina inferior derecha",
        "top-center": "centro superior",
        "bottom-center": "centro inferior"
    }
    print(f"\n   📍 Posición del logo: {position_names.get(position, position)}")
    print(f"   📏 Escala del logo: {scale_percent}% del ancho del banner")
    
    # Create LogoInfo from analysis with placement options
    logo_info = LogoInfo(
        original_path=analysis.original_path,
        processed_path=analysis.processed_path,
        dominant_colors=analysis.dominant_colors,
        color_palette=analysis.color_palette,
        has_transparency=analysis.has_transparency,
        width=analysis.width,
        height=analysis.height,
        position=position,
        scale_percent=scale_percent
    )
    
    # Update brief with logo info
    # Since Pydantic models are immutable by default, we create a new one
    brief_dict = brief.model_dump()
    brief_dict['logo_info'] = logo_info.model_dump()
    updated_brief = Brief.model_validate(brief_dict)
    
    print(f"\n   ✅ Información del logo agregada al brief")
    print(f"   💡 Los colores del logo se usarán para consistencia en el banner")
    print(f"   💡 Se dejará espacio en la {position_names.get(position, position)} para el logo\n")
    
    return updated_brief


def create_sample_brief() -> Brief:
    """Create a sample brief for testing - Healthcare example."""
    # Usar contexto predefinido de healthcare
    healthcare_context = get_industry_context(IndustryType.HEALTHCARE)
    healthcare_context.company_name = "Clínica Demo"
    healthcare_context.color_palette = ["#0066CC", "#00A859", "#FFFFFF"]
    
    return Brief(
        id="brief-demo-clinica-001",
        title="Banner Servicios de Cardiología",
        description="""
        Banner para promocionar los nuevos servicios de cardiología de la clínica.
        Debe transmitir profesionalismo, tecnología de punta y calidez humana.
        Queremos mostrar la relación médico-paciente revisando reportes juntos,
        generando confianza y mostrando el cuidado personalizado que ofrecemos.
        """,
        company_context=healthcare_context,
        scene_preference="Consulta médica",  # Usa la escena típica predefinida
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


def main():
    parser = argparse.ArgumentParser(
        description="AI Design - Generación de banners con IA y aprobación humana"
    )
    parser.add_argument(
        "--config", 
        type=str, 
        help="Ruta al archivo de configuración JSON (para API key)"
    )
    parser.add_argument(
        "--api-key",
        type=str,
        help="OpenAI API key (o usar variable de entorno OPENAI_API_KEY)"
    )
    parser.add_argument(
        "--brief",
        type=str,
        help="Ruta al archivo JSON del brief (ej: briefs/clinica_cardiologia.json)"
    )
    parser.add_argument(
        "--reviewer",
        type=str,
        default="reviewer",
        help="Nombre del revisor"
    )
    parser.add_argument(
        "--demo",
        action="store_true",
        help="Ejecutar con un brief de demostración"
    )
    parser.add_argument(
        "--logo",
        type=str,
        help="Ruta al logo de la empresa (PNG, JPEG, etc.) para extraer paleta de colores y mantener consistencia de marca"
    )
    parser.add_argument(
        "--logo-position",
        type=str,
        choices=["top-left", "top-right", "bottom-left", "bottom-right", "top-center", "bottom-center"],
        default="top-left",
        help="Posición del logo en el banner (default: top-left)"
    )
    parser.add_argument(
        "--logo-scale",
        type=int,
        default=15,
        help="Tamaño del logo como porcentaje del ancho del banner (5-40, default: 15)"
    )
    
    args = parser.parse_args()
    
    # Load settings
    try:
        if args.config:
            settings = load_settings_from_config(args.config)
        elif args.api_key:
            settings = Settings(openai_api_key=args.api_key)
        elif os.getenv("OPENAI_API_KEY"):
            settings = Settings(openai_api_key=os.getenv("OPENAI_API_KEY"))
        else:
            print("❌ Error: Se requiere API key de OpenAI")
            print("   Usa --config, --api-key, o la variable OPENAI_API_KEY")
            sys.exit(1)
    except Exception as e:
        print(f"❌ Error cargando configuración: {e}")
        sys.exit(1)
    
    # Create or load brief
    if args.brief:
        # Load from JSON file
        try:
            brief = load_brief_from_json(args.brief)
            print(f"📋 Brief cargado desde: {args.brief}")
        except Exception as e:
            print(f"❌ Error cargando brief: {e}")
            sys.exit(1)
    elif args.demo:
        brief = create_sample_brief()
        print("📋 Usando brief de demostración")
    else:
        # Default: use demo brief
        brief = create_sample_brief()
        print("📋 Usando brief por defecto (usa --brief para cargar tu propio brief)")
    
    # Process logo if provided
    if args.logo:
        try:
            # Validate logo scale
            logo_scale = max(5, min(40, args.logo_scale))
            if logo_scale != args.logo_scale:
                print(f"⚠️ Logo scale ajustado a {logo_scale}% (debe estar entre 5-40%)")
            
            brief = process_logo_for_brief(
                logo_path=args.logo, 
                brief=brief,
                position=args.logo_position,
                scale_percent=logo_scale
            )
        except Exception as e:
            print(f"⚠️ Error procesando logo: {e}")
            print("   Continuando sin información del logo...")
    
    # Run the workflow
    asyncio.run(run_workflow(settings, brief, args.reviewer))


if __name__ == "__main__":
    main()
