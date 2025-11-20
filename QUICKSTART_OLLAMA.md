# 🚀 Inicio Rápido: Ollama en Docker

## 3 Pasos para Habilitar Post-procesamiento Inteligente

### Paso 1: Habilitar LLM

Edita `docker-compose.web.yml` en la línea 23:

```yaml
# Cambiar esto:
- ENABLE_LLM_POSTPROCESSING=false

# A esto:
- ENABLE_LLM_POSTPROCESSING=true
```

### Paso 2: Construir y Ejecutar

```bash
bash docker-build-web.sh
bash docker-run-web.sh
```

### Paso 3: ¡Listo!

La primera vez descargará el modelo (2-3 minutos). Verás:

```
📦 Starting Ollama server...
✅ Ollama is ready!
📥 Downloading model 'llama3.2:1b' (this may take a few minutes)...
✅ Model downloaded successfully
🌐 Starting Talk to Doc API server...
```

## ✨ Mejoras que Obtendrás

**Antes (sin LLM)**:
```
"el paciente es con ka de kilo u erre o pe i"
"propietario jose luis yanez"
"la bejiga esta normal"
```

**Después (con LLM)**:
```
"El paciente es Kuropi"
"Propietario José Luis Yáñez"
"La vejiga está normal"
```

## 📊 Uso de Recursos

- **Tiempo de inicio**: +30 segundos (primera vez: +3 minutos)
- **RAM adicional**: +2GB
- **Disco**: +1.3GB (modelo)
- **Tiempo por transcripción**: +5-10 segundos

## 🎯 Recomendaciones

### Para Desarrollo (testing rápido)

Deja `ENABLE_LLM_POSTPROCESSING=false` para inicios más rápidos.

### Para Producción (máxima calidad)

Habilita `ENABLE_LLM_POSTPROCESSING=true`.

## 🆘 ¿Problemas?

Ver documentación completa: `OLLAMA_IN_DOCKER.md`

---

**Eso es todo!** 🎉
