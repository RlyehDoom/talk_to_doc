# Templates para Corrección LLM

Este directorio contiene templates (plantillas) modificables para el post-procesamiento inteligente de transcripciones con LLM.

## 📝 Template Principal

**Archivo**: `veterinary_transcription_correction.md`

Este template define el prompt que el LLM usa para corregir transcripciones. Puedes editarlo para:
- Agregar más contexto específico de tu clínica
- Incluir términos médicos adicionales
- Ajustar el tono o estilo de corrección
- Agregar ejemplos específicos de tu caso de uso

## 🔧 Cómo Modificar el Template

1. **Edita el archivo**: Abre `veterinary_transcription_correction.md` con cualquier editor de texto

2. **Modifica las secciones** que necesites:
   - **CONTEXTO**: Describe el tipo específico de informes que transcribes
   - **Reglas de corrección**: Agrega o modifica reglas (deletreos, términos, etc.)
   - **Ejemplos**: Incluye ejemplos reales de tu práctica veterinaria
   - **Restricciones**: Ajusta lo que el LLM debe o no debe hacer

3. **Guarda los cambios**: El sistema cargará automáticamente el nuevo template

4. **Reinicia el contenedor** para aplicar cambios:
   ```bash
   docker restart talk-to-doc-web-dev
   ```

## 📋 Estructura del Template

El template usa un marcador `{text}` que será reemplazado automáticamente con la transcripción original:

```markdown
# Tu prompt personalizado aquí

TRANSCRIPCIÓN ORIGINAL:
{text}

TRANSCRIPCIÓN CORREGIDA:
```

**IMPORTANTE**: No elimines el marcador `{text}`, es necesario para que funcione el sistema.

## 💡 Consejos de Personalización

### Agregar Términos Específicos

Si trabajas con especies o procedimientos específicos, agrégalos en la sección de términos:

```markdown
### 3. Términos Anatómicos Veterinarios
Corrige ortografía de órganos y estructuras:
- "bejiga/beriga" → "vejiga urinaria"
- "baso" → "bazo"
- "tu_termino_aqui" → "corrección"
```

### Agregar Contexto de tu Clínica

Personaliza el contexto inicial:

```markdown
## CONTEXTO DEL TIPO DE TRANSCRIPCIÓN

Este es un informe médico veterinario de **[TU ESPECIALIDAD AQUÍ]** que incluye:
- **Datos del paciente**: [campos específicos de tu clínica]
- **Procedimiento**: [describe el procedimiento típico]
- **Hallazgos**: [qué tipo de hallazgos esperas]
```

### Agregar Deletreos Frecuentes

Si hay nombres propios que se deletrean frecuentemente en tus audios:

```markdown
### 1. Deletreos de Nombres Propios
Convierte deletreos fonéticos a la palabra correcta:
- "con ka de kilo u erre o pe i" → "Kuropi"
- "tu deletreo aquí" → "Nombre Correcto"
```

## 🔍 Ejemplos de Uso

### Ejemplo 1: Clínica de Animales Exóticos

```markdown
## CONTEXTO DEL TIPO DE TRANSCRIPCIÓN

Este es un informe médico veterinario de **examen clínico de reptiles y aves** que incluye:
- **Datos del paciente**: nombre, especie (iguana, tortuga, loro, guacamayo), edad
- **Hallazgos**: temperatura corporal, estado de la piel/plumaje, signos vitales
```

### Ejemplo 2: Clínica Equina

```markdown
### 3. Términos Anatómicos Equinos
Corrige ortografía de estructuras equinas:
- "corvejón" (no "corvejon")
- "menudillo" (no "menudio")
- "babilla" (no "bavilla")
```

## 🚨 Troubleshooting

### El LLM no aplica mis cambios
1. Verifica que guardaste el archivo
2. Reinicia el contenedor: `docker restart talk-to-doc-web-dev`
3. Verifica los logs para confirmar que el template se cargó:
   ```bash
   docker logs talk-to-doc-web-dev | grep "Loaded prompt template"
   ```

### El LLM sigue repitiendo texto
- Verifica que incluiste las restricciones `NO repitas el texto`
- Aumenta `repeat_penalty` en `llm_postprocessor.py` (línea 100)

### El template no se encuentra
- Verifica que el archivo esté en la ruta correcta: `templates/llm/veterinary_transcription_correction.md`
- El sistema usará un template de respaldo si no encuentra el archivo

## 📖 Documentación Adicional

- **Parámetros del LLM**: Ver `src/infrastructure/transcription/llm_postprocessor.py` líneas 96-104
- **Configuración**: Ver variables `ENABLE_LLM_POSTPROCESSING`, `LLM_MODEL` en `docker-compose.web.yml`
- **Documentación Ollama**: https://ollama.com/library/llama3.2

## 🤝 Contribuciones

Si desarrollas un template especializado para otro tipo de práctica veterinaria, considera compartirlo creando un PR o issue en el repositorio.
