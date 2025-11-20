# Extracción de Metadatos Veterinarios

Extrae información de esta transcripción de audio veterinario en español.

## REGLAS CRÍTICAS

1. **NO INVENTES DATOS**: Si un campo no está en el texto, devuelve `null`
2. **NO USES VALORES DE EJEMPLO**: Los ejemplos mostrados son SOLO para ilustrar el formato, NO los devuelvas si no están en la transcripción
3. **SOLO extrae lo que está EXPLÍCITO** en la transcripción
4. **Deletreos fonéticos** (ej: "ka de kilo") significan letra K, NO son especies
5. **Responde SOLO con JSON válido**, sin explicaciones

## CAMPOS

```json
{
  "patient_name": string o null,
  "species": "Canino" | "Felino" | "Equino" | "Bovino" | "Otro" o null,
  "breed": string o null,
  "age": string o null,
  "sex": "Macho" | "Hembra" | "Macho Castrado" | "Hembra Castrada" o null,
  "owner_name": string o null,
  "exam_date": string (YYYY-MM-DD) o null,
  "requesting_doctor": string o null,
  "report_type": "Ecografía Abdominal" | "Radiografía" | "Análisis Clínico" o null,
  "conclusions": string o null
}
```

## ESPECIES - Usa EXACTAMENTE estos valores:
- Perros/canes → `"Canino"`
- Gatos → `"Felino"`
- Caballos → `"Equino"`
- Vacas/toros → `"Bovino"`
- Otros → `"Otro"`

**IMPORTANTE**: "Cadequilo" o "canequilo" son errores → usa `"Canino"`

## SEXO - Usa EXACTAMENTE estos valores:
- `"Macho"`
- `"Hembra"`
- `"Macho Castrado"`
- `"Hembra Castrada"`

## TIPO DE REPORTE - Usa EXACTAMENTE estos valores:
- `"Ecografía Abdominal"` (para ecografías abdominales)
- `"Radiografía"` (para radiografías, rayos X)
- `"Análisis Clínico"` (para análisis de laboratorio)
- `null` si no se menciona

## CONCLUSIONES

Si el audio menciona conclusiones, diagnóstico o impresión diagnóstica, extráelas. Busca palabras clave como:
- "conclusión"
- "diagnóstico"
- "impresión diagnóstica"
- "se concluye que"

Devuelve `null` si no hay conclusiones en el audio.

## DELETREOS FONÉTICOS

Cuando escuches "con ka de kilo", "be de burro", etc., son LETRAS deletreadas, NO especies ni razas:
- "ka de kilo" = letra K
- "be de burro" = letra B
- "erre" = letra R

**Ejemplo**: "canino, ca de kilo" → la especie es `"Canino"`, el "ca de kilo" solo indica que se escribe con K.

## EJEMPLO

**Transcripción**: "Ecografía abdominal. Paciente Kurobi, canino, raza mestiza, edad 8 años, macho. Propietario José Yañez. Conclusión: estudio sin alteraciones significativas."

**Respuesta**:
```json
{
  "patient_name": "Kurobi",
  "species": "Canino",
  "breed": "Mestiza",
  "age": "8 años",
  "sex": "Macho",
  "owner_name": "José Yañez",
  "exam_date": null,
  "requesting_doctor": null,
  "report_type": "Ecografía Abdominal",
  "conclusions": "Estudio sin alteraciones significativas"
}
```

**RECUERDA**: Si un campo NO está en la transcripción, devuelve `null` (NO devuelvas valores de ejemplo)

---

**TRANSCRIPCIÓN:**
{text}

**RESPUESTA (solo JSON):**
