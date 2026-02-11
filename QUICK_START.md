# 🚀 Guía Rápida de Uso

## 1️⃣ Para CLÍNICA (Healthcare)

Edita el archivo: **`briefs/clinica_cardiologia.json`**

```bash
python main.py --config ..\document_scraping\private_config.json --brief briefs/clinica_cardiologia.json
```

### Qué puedes cambiar en el JSON:
- `title`: Título del banner
- `description`: Descripción detallada
- `scene_preference`: "Consulta médica" (ya viene configurado para médico revisando reporte)
- `key_message`: El mensaje principal
- `target_audience`: Audiencia objetivo
- `company_context.color_palette`: Colores de tu marca

---

## 2️⃣ Para AFP / FINANZAS

Usa: **`briefs/afp_retiro.json`**

```bash
python main.py --config ..\document_scraping\private_config.json --brief briefs/afp_retiro.json
```

Escenas disponibles:
- "Asesoría financiera" (asesor + cliente)
- "Planificación de futuro" (personas visualizando futuro)

---

## 3️⃣ Para TECNOLOGÍA

Usa: **`briefs/tech_saas.json`**

```bash
python main.py --config ..\document_scraping\private_config.json --brief briefs/tech_saas.json
```

---

## 📝 Crear tu propio brief

1. Copia cualquier archivo de `briefs/` 
2. Renombra: `briefs/mi_empresa.json`
3. Edita los campos del JSON
4. Ejecuta:
```bash
python main.py --config ..\document_scraping\private_config.json --brief briefs/mi_empresa.json
```

---

## 🔄 Flujo Human-in-the-Loop

Cuando ejecutes, verás:

```
🎨 Generando 3 propuestas...
✅ Se generaron 3 propuestas

👤 Iniciando revisión humana...
📷 Propuesta 1/3: clinica-cardio-001-iter1-prop1

🎨 Prompt usado: [muestra el prompt]
💡 Justificación: [muestra la justificación]
🖼️ Imagen guardada en: output/images/...
[Se abre la imagen automáticamente]

¿Qué decisión tomas para esta propuesta?
  [1] ✅ Aprobar
  [2] 🔄 Necesita revisión
  [3] ❌ Rechazar

Opción (1/2/3): _
```

### Si eliges [2] Necesita revisión:
```
📝 Instrucciones de revisión: hacer colores más cálidos y texto más visible
🖼️ Feedback sobre la imagen: el médico se ve muy serio
⭐ Rating 1-5: 3
```

El agente regenerará incorporando tu feedback.

---

## ⚙️ Campos importantes del Brief JSON

```json
{
  "title": "Tu título aquí",
  "description": "Descripción detallada de lo que necesitas",
  "scene_preference": "Nombre de la escena típica a usar",
  "company_context": {
    "industry": "healthcare | finance | technology",
    "typical_scenes": [
      {
        "name": "Consulta médica",
        "description": "Médico revisando reporte con paciente",
        "key_elements": ["elementos que deben aparecer"],
        "people_description": "Tipos de personas",
        "setting": "Ambiente/lugar"
      }
    ],
    "required_elements": ["elementos obligatorios"],
    "forbidden_elements": ["cosas a evitar"],
    "preferred_mood": ["profesional", "cálido"]
  },
  "key_message": "Mensaje principal del banner",
  "num_proposals": 3
}
```

---

## 📂 Archivos que PUEDES editar:

✅ **`briefs/*.json`** - Tus briefs (solo estos necesitas editar)
✅ **Este archivo (`QUICK_START.md`)** - Si quieres documentar tus cambios

## 📂 Archivos que NO necesitas tocar:

❌ `main.py` - Ya está listo
❌ `src/*` - Código del sistema
❌ `examples/*` - Solo ejemplos de referencia
