# Veterinary Terms - Diccionario de Correcciones

## Descripción

El archivo `veterinary_terms.json` contiene todas las correcciones automáticas que se aplican a las transcripciones veterinarias. Este enfoque permite:

✅ **Fácil mantenimiento**: Agregar términos sin modificar código
✅ **Centralización**: Todos los términos en un solo lugar
✅ **Versionable**: Control de cambios con Git
✅ **Extensible**: Agregar categorías y patrones nuevos

## Estructura del JSON

```json
{
  "word_corrections": {
    "_comment": "Comentario explicativo",
    "category_name": {
      "palabra_incorrecta": "palabra_correcta",
      ...
    }
  },
  "phrase_patterns": {
    "pattern_name": {
      "pattern": "regex_pattern",
      "replacement": "replacement_string",
      "flags": ["IGNORECASE"],
      "description": "Descripción del patrón"
    }
  },
  "species_normalization": {
    "variante": "forma_normalizada"
  }
}
```

## Categorías Actuales

### 1. Términos Anatómicos (`anatomical_terms`)

Órganos y estructuras del cuerpo:
```json
"anatomical_terms": {
  "vejiga": "vejiga",
  "bejiga": "vejiga",      // Error común
  "riñón": "riñón",
  "rinon": "riñón"         // Sin acento
}
```

**Términos incluidos**:
- Vejiga, uretra, vesícula biliar
- Riñones (izquierdo y derecho)
- Bazo, hígado, páncreas
- Estómago, duodeno, yeyuno, íleon, colon
- Adrenales, linfonodos
- Cavidad peritoneal, diafragma

### 2. Términos Médicos (`medical_terms`)

Términos técnicos de ecografía y exámenes:
```json
"medical_terms": {
  "ecografía": "ecografía",
  "ecografia": "ecografía",
  "pletórica": "pletórica",
  "pletorica": "pletórica"
}
```

**Términos incluidos**:
- Ecográfico, ecogenicidad, ecotextura
- Pletórica, semipletórica, anecoico
- Homogéneo, heterogéneo
- Arquitectura, parénquima, cortical
- Distensión, motilidad, patrón
- Vascular, intrahepático, portal

### 3. Términos de Paciente (`patient_terms`)

Información demográfica del paciente:
```json
"patient_terms": {
  "raza": "raza",
  "rasa": "raza",          // Tu caso específico
  "años": "años",
  "ano": "años"
}
```

**Términos incluidos**:
- Raza, edad, años, meses
- Macho, hembra, castrado/a
- Propietario/a
- Canino/a, felino/a, equino/a, bovino/a

### 4. Términos Clínicos (`clinical_terms`)

Descripciones de hallazgos:
```json
"clinical_terms": {
  "normal": "normal",
  "conservada": "conservada",
  "aumentado": "aumentado",
  "líquido": "líquido",
  "liquido": "líquido"
}
```

## Patrones de Frases (`phrase_patterns`)

Para correcciones contextuales más complejas:

```json
"breed_pattern": {
  "pattern": "\\brasa\\s+([a-záéíóúñ]+)",
  "replacement": "raza \\1",
  "flags": ["IGNORECASE"],
  "description": "Corrección de 'rasa mestiza' a 'raza mestiza'"
}
```

**Patrones incluidos**:
- Corrección de "rasa [raza]" → "raza [raza]"
- Edad: "X ano" → "X años"
- Órganos en contexto: "la bejiga" → "la vejiga"
- Normalización: "sexo masculino", "doctor solicitante"

## Cómo Agregar Nuevos Términos

### Opción 1: Editar JSON Directamente

1. **Abrir** `veterinary_terms.json`
2. **Encontrar** la categoría apropiada
3. **Agregar** el término:

```json
"anatomical_terms": {
  "nuevo_error": "término_correcto",
  "utero": "útero",
  "prostata": "próstata"
}
```

4. **Guardar** el archivo
5. **Reiniciar** el servicio (los cambios se cargan al inicio)

### Opción 2: Script de Ayuda (Próximamente)

```bash
python scripts/add_veterinary_term.py \
  --incorrect "prostata" \
  --correct "próstata" \
  --category "anatomical_terms"
```

## Ejemplos de Uso

### Agregar un Nuevo Órgano

```json
"anatomical_terms": {
  "prostata": "próstata",
  "prostata": "próstata",
  "utero": "útero",
  "útero": "útero"
}
```

### Agregar una Nueva Raza Común

```json
"patient_terms": {
  "pastor aleman": "pastor alemán",
  "golden retrieber": "golden retriever",
  "chiuaua": "chihuahua"
}
```

### Agregar un Nuevo Patrón

```json
"new_pattern": {
  "pattern": "\\butero\\b",
  "replacement": "útero",
  "flags": ["IGNORECASE"],
  "description": "Corrección de útero sin acento"
}
```

## Flags Disponibles

- `IGNORECASE`: Ignorar mayúsculas/minúsculas
- `MULTILINE`: Múltiples líneas (^ y $ coinciden con inicio/fin de línea)
- `DOTALL`: `.` incluye saltos de línea

## Validación

Después de agregar términos, verificar con:

```bash
# Ejecutar tests
python -m pytest tests/unit/test_transcription_postprocessor.py -v

# Probar con texto de ejemplo
python -c "
from src.infrastructure.transcription.transcription_postprocessor import TranscriptionPostProcessor
processor = TranscriptionPostProcessor()
result = processor.process('texto con error a probar')
print(result)
"
```

## Mejores Prácticas

### ✅ DO (Hacer)

1. **Agregar variantes comunes**: "rinon", "riñon", "riñón"
2. **Incluir masculino y femenino**: "pletórica", "pletórico"
3. **Documentar el origen**: Agregar comment si es de un caso específico
4. **Probar después de agregar**: Ejecutar tests
5. **Commit con mensaje claro**: "Add correction for 'útero' term"

### ❌ DON'T (No hacer)

1. **No duplicar términos**: Revisar primero si ya existe
2. **No usar regex complejos sin descripción**: Documentar bien
3. **No eliminar términos sin verificar**: Puede romper tests
4. **No usar caracteres especiales sin escapar**: `\b`, `\s`, etc.

## Estadísticas Actuales

Ejecutar para ver estadísticas:

```bash
python -c "
import json
with open('src/infrastructure/transcription/veterinary_terms.json', 'r', encoding='utf-8') as f:
    data = json.load(f)

word_count = sum(len(v) for k,v in data['word_corrections'].items() if not k.startswith('_'))
pattern_count = len([k for k in data['phrase_patterns'].keys() if not k.startswith('_')])

print(f'Correcciones de palabras: {word_count}')
print(f'Patrones de frases: {pattern_count}')
print(f'Normalizaciones de especies: {len(data[\"species_normalization\"])}')
"
```

## Extraer Términos de Documentos

Para extraer términos automáticamente de un documento .docx:

```bash
python scripts/extract_terms_from_docx.py "Informe Eco Abd.docx"
```

Esto generará una lista de términos médicos encontrados que puedes revisar y agregar al JSON.

## Respaldo

Antes de modificaciones grandes:

```bash
# Hacer backup
cp veterinary_terms.json veterinary_terms.json.backup

# Si algo falla, restaurar
cp veterinary_terms.json.backup veterinary_terms.json
```

## Versionado

El archivo está bajo control de versiones Git. Ver historial:

```bash
git log -p -- src/infrastructure/transcription/veterinary_terms.json
```

## Soporte

Para agregar términos masivamente o automatizar, contactar al equipo de desarrollo.

---

**Última actualización**: Noviembre 2025
**Mantenedor**: Talk to Doc Team
**Términos totales**: ~150+ correcciones
