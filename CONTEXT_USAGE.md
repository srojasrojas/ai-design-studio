# Uso del Sistema con Contextos de Empresa

## 📋 Definiciones de Empresa/Industria

El sistema ahora soporta **contextos de empresa/industria** reutilizables que definen:

- ✅ **Escenas típicas**: Situaciones comunes para generar (ej: "médico revisando reporte con paciente")
- ✅ **Elementos visuales esperados**: Objetos, personas, ambientes característicos
- ✅ **Restricciones**: Qué evitar según la industria
- ✅ **Estilos visuales**: Fotorrealista, corporativo, minimalista, etc.
- ✅ **Paleta de colores**: Colores de marca
- ✅ **Guías de diversidad**: Representación de personas

## 🎯 Ejemplo: Clínica

Para tu caso de la clínica, ahora el brief incluye:

```python
from src.models.company_context import get_industry_context, IndustryType
from src.models.brief import Brief

# Obtener contexto predefinido de healthcare
healthcare_context = get_industry_context(IndustryType.HEALTHCARE)

brief = Brief(
    id="clinica-cardio-001",
    title="Banner Servicios de Cardiología",
    description="Banner mostrando médico revisando reporte con paciente...",
    company_context=healthcare_context,
    scene_preference="Consulta médica",  # ← Especifica la escena
    ...
)
```

### Escenas predefinidas para Healthcare:

1. **"Consulta médica"**: Médico revisando reporte junto a paciente
   - Elementos: estetoscopio, bata blanca, tablet, reporte médico
   - Personas: Médico profesional + paciente
   - Setting: Consultorio moderno con luz natural

2. **"Equipo médico"**: Profesionales colaborando
   - Elementos: Batas médicas, tecnología médica
   - Personas: Equipo diverso de profesionales

3. **"Atención personalizada"**: Interacción empática médico-paciente
   - Elementos: Gestos de cuidado, sonrisas cálidas
   - Personas: Profesional + paciente en conversación

## 🏢 Contextos Predefinidos

### Healthcare (Clínicas/Hospitales)
```python
get_industry_context(IndustryType.HEALTHCARE)
```
- Escenas: Consulta médica, equipo médico, atención personalizada
- Mood: Profesional, cálido, confiable
- Evita: Sangre, procedimientos invasivos, dolor

### Finance (AFP/Bancos)
```python
get_industry_context(IndustryType.FINANCE)
```
- Escenas: Asesoría financiera, planificación de futuro
- Mood: Profesional, confiable, aspiracional
- Evita: Dinero en efectivo excesivo, lujo ostentoso

### Technology
```python
get_industry_context(IndustryType.TECHNOLOGY)
```
- Escenas: Colaboración digital, innovación
- Mood: Innovador, dinámico, creativo

## 📁 Crear Contexto Personalizado

### Opción 1: En código Python

```python
from src.models.company_context import CompanyContext, TypicalScene

mi_clinica = CompanyContext(
    id="mi-clinica-001",
    company_name="Clínica Mi Salud",
    industry=IndustryType.HEALTHCARE,
    color_palette=["#0066CC", "#00A859"],
    typical_scenes=[
        TypicalScene(
            name="Consulta cardiología",
            description="Cardiólogo mostrando electrocardiograma a paciente",
            key_elements=["electrocardiograma", "estetoscopio", "monitor"],
            people_description="Cardiólogo y paciente adulto",
            setting="Consultorio de cardiología moderno"
        )
    ],
    required_elements=["profesionalismo", "tecnología", "calidez"],
    forbidden_elements=["sangre", "agujas visibles", "dolor"],
    preferred_mood=["profesional", "confiable", "acogedor"]
)
```

### Opción 2: Archivo JSON reutilizable

Crear `mi_clinica.json`:
```json
{
  "id": "mi-clinica-001",
  "company_name": "Clínica Mi Salud",
  "industry": "healthcare",
  "typical_scenes": [
    {
      "name": "Consulta médica",
      "description": "Médico revisando reporte junto a paciente",
      "key_elements": ["estetoscopio", "bata blanca", "tablet"],
      "people_description": "Médico profesional y paciente",
      "setting": "Consultorio moderno con luz natural"
    }
  ],
  "required_elements": ["profesionalismo", "calidez"],
  "forbidden_elements": ["sangre", "dolor"],
  "preferred_mood": ["profesional", "acogedor"]
}
```

Luego cargar:
```python
from src.utils import load_company_context

context = load_company_context("mi_clinica.json")
brief.company_context = context
```

## 🚀 Uso en el workflow

```python
# 1. Crear o cargar contexto
from src.models.company_context import get_industry_context, IndustryType
healthcare_context = get_industry_context(IndustryType.HEALTHCARE)

# 2. Crear brief con ese contexto
brief = Brief(
    id="banner-001",
    title="Banner Nuevo Servicio",
    description="...",
    company_context=healthcare_context,
    scene_preference="Consulta médica",  # Escena específica
    ...
)

# 3. El agente usa automáticamente este contexto
# para generar prompts optimizados
```

## 📚 Ver ejemplos completos

```bash
# Ver todos los ejemplos de briefs con contextos
python examples/brief_examples.py

# Listar contextos disponibles
python src/utils/context_loader.py
```

## 🔄 Flujo completo

1. **Define el contexto de tu empresa** (una sola vez)
   - Escenas típicas
   - Elementos visuales
   - Restricciones

2. **Guarda el contexto** en JSON para reutilizarlo

3. **Crea briefs** referenciando el contexto y escena específica

4. **El agente genera** prompts incorporando todo el contexto automáticamente

## 📝 Archivos de ejemplo incluidos

- `examples/company_contexts/clinica_salud_plus.json` - Clínica completa
- `examples/company_contexts/afp_futuro_seguro.json` - Institución financiera
- `examples/brief_examples.py` - 4 ejemplos de briefs con contextos
