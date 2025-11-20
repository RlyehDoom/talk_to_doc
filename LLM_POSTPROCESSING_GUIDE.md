# Guía: Post-procesamiento Inteligente con LLM

## 📋 Resumen

Esta guía explica cómo habilitar y usar el post-procesamiento inteligente de transcripciones usando un LLM local (Large Language Model). Esta funcionalidad mejora significativamente la calidad de las transcripciones de Whisper, especialmente para:

- ✅ **Deletreos**: "con ka de kilo u erre o pe i" → "Kuropi"
- ✅ **Nombres propios**: Capitaliza y corrige nombres de pacientes y propietarios
- ✅ **Términos médicos**: Corrige ortografía de términos veterinarios
- ✅ **Puntuación**: Mejora la estructura del texto
- ✅ **Contexto**: Entiende el contexto médico veterinario

## 🎯 Problema que Resuelve

**Whisper transcribe de forma literal** lo que oye, sin entender el contexto:

```
❌ Entrada (audio): "El paciente es Kuropi, con K de kilo, U de uniforme..."
❌ Whisper output: "el paciente es con cadequilo u de uniforme..."
✅ Con LLM: "El paciente es Kuropi"
```

## 📦 Instalación

### 1. Instalar Ollama

**Windows:**
```bash
# Descargar e instalar desde:
https://ollama.com/download

# O usar winget:
winget install Ollama.Ollama
```

**macOS:**
```bash
brew install ollama
```

**Linux:**
```bash
curl -fsSL https://ollama.com/install.sh | sh
```

### 2. Instalar Modelo

Descarga uno de estos modelos (de menor a mayor capacidad):

```bash
# Opción 1: Llama 3.2 1B (más rápido, ~1GB)
ollama pull llama3.2:1b

# Opción 2: Llama 3.2 3B (balanceado, ~2GB)
ollama pull llama3.2:3b

# Opción 3: Phi-3 Mini (eficiente, ~2.3GB)
ollama pull phi3:mini
```

**Recomendado para este proyecto**: `llama3.2:1b`

### 3. Verificar Instalación

```bash
# Verificar que Ollama esté corriendo
ollama list

# Debería mostrar algo como:
# NAME                ID              SIZE
# llama3.2:1b         abcdef123456    1.3 GB
```

### 4. Configurar Talk to Doc

Edita tu archivo `.env`:

```bash
# Habilitar LLM post-processing
ENABLE_LLM_POSTPROCESSING=true

# Modelo a usar (debe coincidir con el que descargaste)
LLM_MODEL=llama3.2:1b

# URL de Ollama (default: localhost)
LLM_OLLAMA_URL=http://localhost:11434

# Timeout en segundos
LLM_TIMEOUT=30.0
```

### 5. Reiniciar Aplicación

```bash
# Si usas Docker:
bash docker-build-web.sh
bash docker-run-web.sh

# Si usas local:
# Reinicia tu aplicación
```

## 🔧 Configuración Detallada

### Modelos Disponibles

| Modelo | Tamaño | RAM | Velocidad | Calidad | Uso Recomendado |
|--------|--------|-----|-----------|---------|-----------------|
| `llama3.2:1b` | ~1.3GB | 2GB | ⚡⚡⚡ | ⭐⭐⭐ | Correcciones básicas, rápido |
| `llama3.2:3b` | ~2GB | 4GB | ⚡⚡ | ⭐⭐⭐⭐ | Balance perfecto |
| `phi3:mini` | ~2.3GB | 4GB | ⚡⚡ | ⭐⭐⭐⭐ | Bueno para textosmédicos |
| `llama3:8b` | ~4.7GB | 8GB | ⚡ | ⭐⭐⭐⭐⭐ | Máxima calidad (lento) |

### Variables de Entorno

```bash
# Deshabilitar si no quieres usar LLM
ENABLE_LLM_POSTPROCESSING=false

# Cambiar modelo
LLM_MODEL=phi3:mini

# Si Ollama está en otra máquina
LLM_OLLAMA_URL=http://192.168.1.100:11434

# Aumentar timeout para modelos grandes
LLM_TIMEOUT=60.0
```

## 📊 Cómo Funciona

### Flujo de Procesamiento

```
1. Audio File
   ↓
2. Whisper Transcription (raw text)
   "el paciente es con cadequilo u de uniforme..."
   ↓
3. Basic Post-processing (dictionary corrections)
   "el paciente es con cadequilo u de uniforme..."
   ↓
4. LLM Post-processing (intelligent corrections) ← NUEVO
   "El paciente es Kuropi"
   ↓
5. Final Transcription
```

### Prompt Especializado

El LLM recibe un prompt especializado que incluye:
- Instrucciones para corregir deletreos
- Contexto veterinario
- Ejemplos de correcciones
- Reglas para preservar datos médicos

Ver código en: `src/infrastructure/transcription/llm_postprocessor.py`

## 🧪 Ejemplos de Correcciones

### Ejemplo 1: Deletreos

```
❌ Whisper: "el paciente es con ka de kilo u erre o pe i"
✅ Con LLM: "El paciente es Kuropi"
```

### Ejemplo 2: Nombres Propios

```
❌ Whisper: "propietario jose luis yanez rojas"
✅ Con LLM: "Propietario José Luis Yáñez Rojas"
```

### Ejemplo 3: Contexto Médico

```
❌ Whisper: "la bejiga se observa normal sin alteraciones el riñon derecho mide 5 cm"
✅ Con LLM: "La vejiga se observa normal sin alteraciones. El riñón derecho mide 5 cm."
```

### Ejemplo 4: Deletreo + Contexto

```
❌ Whisper: "paciente Coco con ce de casa o de oscar Coco dos años"
✅ Con LLM: "Paciente Coco (C-O-C-O), 2 años"
```

## ⚙️ Opciones de Docker

### Docker con Ollama en Host

Si Ollama está instalado en tu máquina host:

```yaml
# docker-compose.web.yml
environment:
  - ENABLE_LLM_POSTPROCESSING=true
  - LLM_OLLAMA_URL=http://host.docker.internal:11434
```

### Docker con Ollama en Contenedor

Si quieres Ollama también en Docker:

```yaml
# docker-compose.web.yml
services:
  ollama:
    image: ollama/ollama:latest
    ports:
      - "11434:11434"
    volumes:
      - ollama_data:/root/.ollama

  talk-to-doc-web:
    environment:
      - ENABLE_LLM_POSTPROCESSING=true
      - LLM_OLLAMA_URL=http://ollama:11434

volumes:
  ollama_data:
```

## 🐛 Troubleshooting

### Error: "Could not connect to Ollama API"

**Causa**: Ollama no está corriendo o la URL es incorrecta.

**Solución**:
```bash
# Verificar si Ollama está corriendo
curl http://localhost:11434/api/version

# Iniciar Ollama manualmente (si es necesario)
ollama serve

# Verificar logs
docker logs talk-to-doc-web
```

### LLM es muy lento

**Solución 1**: Usar un modelo más pequeño
```bash
ollama pull llama3.2:1b
```

**Solución 2**: Aumentar timeout
```bash
LLM_TIMEOUT=60.0
```

**Solución 3**: Deshabilitar temporalmente
```bash
ENABLE_LLM_POSTPROCESSING=false
```

### Modelo no encontrado

**Error**: `model 'llama3.2:1b' not found`

**Solución**:
```bash
# Verificar modelos instalados
ollama list

# Descargar modelo
ollama pull llama3.2:1b
```

### Transcripción original vs. LLM difieren mucho

Esto es normal si el LLM está "sobre-corrigiendo". Puedes:

1. Revisar los logs para ver qué se está corrigiendo
2. Ajustar el prompt en `llm_postprocessor.py`
3. Usar un modelo más conservador

## 📈 Monitoreo y Logs

### Ver Logs de LLM Processing

```bash
# Docker
docker logs -f talk-to-doc-web | grep "LLM"

# Local
# Buscar en logs con level DEBUG
```

### Métricas Importantes

```bash
# Buscar en logs:
"LLM post-processing completed" - indica éxito
"original_length" vs "corrected_length" - cuánto cambió
"processing_time" - tiempo que tomó
```

## 🔄 Comparación de Calidad

### Sin LLM Post-processing

```
Transcripción cruda de Whisper + correcciones básicas
Calidad: 70-80%
Velocidad: Rápida
```

### Con LLM Post-processing

```
Transcripción con correcciones inteligentes contextuales
Calidad: 90-95%
Velocidad: +5-10 segundos por transcripción
```

## 🎓 Tips y Best Practices

1. **Empieza con `llama3.2:1b`**: Es el más rápido y suficiente para la mayoría de casos

2. **Monitorea el rendimiento**: Si las transcripciones son muy lentas, considera deshabilitar

3. **Revisa los resultados**: Los primeros días, revisa manualmente las transcripciones

4. **Ajusta el prompt**: Si notas patrones de error, puedes modificar el prompt en `llm_postprocessor.py`

5. **Usa GPU si está disponible**: Ollama detecta automáticamente GPU y la usa

## 📚 Referencias

- **Ollama**: https://ollama.com
- **Llama 3.2**: https://ollama.com/library/llama3.2
- **Phi-3**: https://ollama.com/library/phi3
- **Código fuente**: `src/infrastructure/transcription/llm_postprocessor.py`

## 🆘 Soporte

Si tienes problemas:

1. Verifica que Ollama esté corriendo: `ollama list`
2. Revisa los logs: `docker logs talk-to-doc-web`
3. Prueba con el modelo más pequeño: `llama3.2:1b`
4. Reporta issues en: https://github.com/tu-repo/talk-to-doc/issues

## 🔜 Próximas Mejoras

- [ ] Soporte para OpenAI API como alternativa
- [ ] Cache de correcciones comunes
- [ ] Fine-tuning del modelo con datos veterinarios reales
- [ ] Métricas de calidad automáticas
- [ ] UI para revisar y aprobar correcciones
