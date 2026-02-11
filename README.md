# AI Design - Banner Generation with Human-in-the-Loop

Sistema de generación de imágenes (banners, stock images) usando IA con aprobación humana, implementado con PydanticAI.

## 🎯 Flujo de Trabajo

```
1. Brief → 2. Agente genera 2-4 propuestas → 3. Revisión humana → 4. Ajustes (iteración) → 5. Entrega final
```

### Características

- ✅ **Generación automática** de prompts optimizados para DALL-E 3
- ✅ **Human-in-the-Loop**: Aprobación, rechazo o solicitud de cambios
- ✅ **Control de marca**: Guías de colores, estilo y elementos prohibidos
- ✅ **Trazabilidad**: Registro completo de prompts y versiones
- ✅ **Persistencia**: Sesiones guardadas en JSON para auditoría

## 📁 Estructura del Proyecto

```
ai_design/
├── main.py                    # Entry point
├── pyproject.toml             # Dependencies
├── .env.example               # Environment template
├── src/
│   ├── config.py              # Settings management
│   ├── models/                # Pydantic models
│   │   ├── brief.py           # Input brief model
│   │   ├── proposal.py        # Generated proposal model
│   │   ├── feedback.py        # Human feedback model
│   │   └── session.py         # Session tracking
│   ├── agents/                # AI agents
│   │   ├── prompt_builder.py  # Prompt generation agent
│   │   └── image_generator.py # Image generation orchestrator
│   └── workflow/              # Workflow management
│       ├── orchestrator.py    # Main workflow logic
│       └── review_interface.py # Human review CLI
└── output/                    # Generated content
    ├── images/                # Generated images
    └── sessions/              # Session data (JSON)
```

## 🚀 Instalación

```bash
# Crear entorno virtual
python -m venv venv
venv\Scripts\activate  # Windows
# source venv/bin/activate  # Linux/Mac

# Instalar dependencias
pip install -e .

# O instalar directamente
pip install pydantic pydantic-settings pydantic-ai openai httpx
```

## ⚙️ Configuración

### Opción 1: Variable de entorno
```bash
set OPENAI_API_KEY=sk-your-key-here  # Windows
# export OPENAI_API_KEY=sk-your-key-here  # Linux/Mac
```

### Opción 2: Archivo .env
```bash
cp .env.example .env
# Editar .env con tu API key
```

### Opción 3: Archivo de configuración
Usar un archivo JSON de configuración (compatible con el formato existente):
```bash
python main.py --config path/to/config.json
```

## 🎨 Uso

### Modo Demo
```bash
python main.py --demo
```

### Con configuración personalizada
```bash
python main.py --config ../document_scraping/private_config.json --reviewer "Maria Garcia"
```

### Programático
```python
import asyncio
from src.config import Settings
from src.models.brief import Brief, BrandGuidelines
from src.workflow.orchestrator import WorkflowOrchestrator

async def generate_banner():
    settings = Settings(openai_api_key="sk-...")
    
    brief = Brief(
        id="my-banner-001",
        title="Banner Promocional",
        description="Banner para campaña de verano",
        dimensions="1200x628",
        num_proposals=3,
        brand_guidelines=BrandGuidelines(
            primary_colors=["#FF6B6B", "#4ECDC4"],
            style="moderno y vibrante"
        )
    )
    
    orchestrator = WorkflowOrchestrator(settings)
    session = await orchestrator.start_session(brief)
    session = await orchestrator.generate_proposals(session)
    
    # Las propuestas están en session.latest_proposals
    for proposal in session.latest_proposals.proposals:
        print(f"Propuesta: {proposal.id}")
        print(f"Imagen: {proposal.image_path}")

asyncio.run(generate_banner())
```

## 📋 Modelos Principales

### Brief (Entrada)
```python
Brief(
    id="brief-001",
    title="Título del proyecto",
    description="Descripción detallada...",
    target_audience="Audiencia objetivo",
    dimensions="1200x628",
    tone="profesional",
    key_message="Mensaje principal",
    brand_guidelines=BrandGuidelines(...),
    num_proposals=3
)
```

### ImageProposal (Salida)
```python
ImageProposal(
    id="prop-001",
    prompt_used="...",
    image_url="https://...",
    image_path="output/images/...",
    suggested_text="Texto sugerido",
    rationale="Justificación del diseño",
    status="pending|approved|rejected|needs_revision"
)
```

### HumanFeedback (Revisión)
```python
HumanFeedback(
    proposal_id="prop-001",
    reviewer="nombre",
    status="approved|rejected|needs_revision",
    comments="Comentarios generales",
    revision_instructions="Instrucciones específicas",
    rating=4
)
```

## 🔄 Flujo de Iteración

1. **Brief**: Usuario define el brief con requisitos
2. **Generación**: Agente crea N propuestas con DALL-E 3
3. **Revisión**: Humano revisa cada propuesta
   - ✅ Aprobar → Seleccionar como final
   - 🔄 Necesita revisión → Nueva iteración con feedback
   - ❌ Rechazar → Descartar
4. **Iteración**: Si hay revisiones, se regeneran incorporando feedback
5. **Entrega**: Propuesta final + registro completo de versiones

## 📊 Trazabilidad

Cada sesión guarda:
- Brief original
- Todas las propuestas generadas
- Prompts usados en cada versión
- Feedback de cada revisión
- Historial de iteraciones
- Propuesta final seleccionada

Los datos se guardan en `output/sessions/{session_id}.json`

## 🛠️ Extensibilidad

### Agregar nuevo tipo de imagen
Extender `Brief.use_case` y ajustar prompts en `PromptBuilderAgent`

### Cambiar modelo de imagen
Modificar `Settings.image_model` (soporta DALL-E 3)

### Integrar con UI web
Reemplazar `ReviewInterface` con endpoints API

## 📝 Licencia

MIT
