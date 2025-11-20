# Ollama en Docker - Guía Completa

## 📦 Resumen

Esta guía explica cómo usar el post-procesamiento inteligente con LLM (Ollama) **dentro del mismo contenedor Docker** de Talk to Doc. No necesitas instalar nada en tu máquina host.

## ✨ Características

- ✅ **Todo en un contenedor**: Ollama está integrado en el mismo contenedor
- ✅ **Persistencia de modelos**: Los modelos se guardan en un volumen Docker
- ✅ **Auto-descarga**: El modelo se descarga automáticamente en el primer inicio
- ✅ **Sin instalación externa**: No necesitas instalar Ollama en tu máquina
- ✅ **Fácil de habilitar/deshabilitar**: Solo cambia una variable de entorno

## 🚀 Inicio Rápido

### 1. Habilitar LLM Post-processing

Edita `docker-compose.web.yml` y cambia:

```yaml
# LLM Post-Processing (Ollama)
- ENABLE_LLM_POSTPROCESSING=true  # Cambiar a true
- LLM_MODEL=llama3.2:1b
```

### 2. Construir y Ejecutar

```bash
# Construir imagen (incluye Ollama)
bash docker-build-web.sh

# Ejecutar en producción
bash docker-run-web.sh

# O ejecutar en desarrollo
bash docker-run-web-dev.sh
```

### 3. Primer Inicio (Descarga del Modelo)

La primera vez que ejecutes con `ENABLE_LLM_POSTPROCESSING=true`, verás:

```
📦 Starting Ollama server...
⏳ Waiting for Ollama to be ready...
✅ Ollama is ready!
🤖 LLM post-processing is enabled
📥 Downloading model 'llama3.2:1b' (this may take a few minutes)...
✅ Model 'llama3.2:1b' downloaded successfully
🌐 Starting Talk to Doc API server...
```

**Tiempo estimado de descarga**: 2-3 minutos (depende de tu conexión)
**Tamaño del modelo**: ~1.3GB

### 4. Inicios Posteriores

Los siguientes inicios serán mucho más rápidos:

```
📦 Starting Ollama server...
✅ Ollama is ready!
🤖 LLM post-processing is enabled
✅ Model 'llama3.2:1b' is already available
🌐 Starting Talk to Doc API server...
```

## 🎯 Cómo Funciona

### Arquitectura

```
┌─────────────────────────────────────┐
│   Docker Container                   │
│                                      │
│  ┌──────────────┐  ┌──────────────┐│
│  │   Ollama     │  │  Talk to Doc ││
│  │   Service    │◄─┤  API Server  ││
│  │ (port 11434) │  │ (port 8082)  ││
│  └──────────────┘  └──────────────┘│
│         │                            │
│         ▼                            │
│  ┌──────────────┐                   │
│  │Ollama Models │                   │
│  │  (Volume)    │                   │
│  └──────────────┘                   │
└─────────────────────────────────────┘
```

### Flujo de Inicio

1. **Docker inicia el contenedor**
2. **Script de entrypoint** (`docker-entrypoint-prod.sh`):
   - Inicia Ollama en background
   - Espera a que Ollama esté listo (max 60 segundos)
   - Si `ENABLE_LLM_POSTPROCESSING=true`:
     - Verifica si el modelo está descargado
     - Descarga el modelo si no existe
   - Inicia la API de Talk to Doc
3. **Aplicación lista** para recibir requests

## ⚙️ Configuración

### Variables de Entorno

En `docker-compose.web.yml`:

```yaml
environment:
  # Habilitar/deshabilitar LLM post-processing
  - ENABLE_LLM_POSTPROCESSING=true

  # Modelo a usar (ver opciones abajo)
  - LLM_MODEL=llama3.2:1b

  # URL de Ollama (dentro del contenedor)
  - LLM_OLLAMA_URL=http://localhost:11434

  # Timeout para requests LLM (segundos)
  - LLM_TIMEOUT=30.0
```

### Modelos Disponibles

| Modelo | Tamaño | RAM Mínima | Velocidad | Calidad | Recomendado Para |
|--------|--------|------------|-----------|---------|------------------|
| `llama3.2:1b` | ~1.3GB | 2GB | ⚡⚡⚡ | ⭐⭐⭐ | **✅ Recomendado** - Rápido y efectivo |
| `llama3.2:3b` | ~2GB | 4GB | ⚡⚡ | ⭐⭐⭐⭐ | Balance entre velocidad y calidad |
| `phi3:mini` | ~2.3GB | 4GB | ⚡⚡ | ⭐⭐⭐⭐ | Bueno para texto médico |
| `llama3:8b` | ~4.7GB | 8GB | ⚡ | ⭐⭐⭐⭐⭐ | Máxima calidad (más lento) |

**Para cambiar de modelo**, edita:
```yaml
- LLM_MODEL=phi3:mini  # Por ejemplo
```

Luego reconstruye:
```bash
bash docker-build-web.sh
bash docker-run-web.sh
```

## 📊 Volúmenes Persistentes

### Volumen de Modelos Ollama

Los modelos se guardan en un volumen Docker persistente:

```yaml
volumes:
  ollama-models:
    name: talk-to-doc-ollama-models
```

**Beneficios**:
- ✅ No se descargan en cada reconstrucción
- ✅ Persisten entre actualizaciones del contenedor
- ✅ Se comparten entre contenedores si usas múltiples instancias

### Ver Modelos Descargados

```bash
# Listar modelos en el volumen
docker exec talk-to-doc-web ollama list

# Debería mostrar:
# NAME              ID              SIZE
# llama3.2:1b       abc123...       1.3 GB
```

### Limpiar Modelos (Liberar Espacio)

Si quieres eliminar modelos descargados:

```bash
# Opción 1: Eliminar modelo específico desde el contenedor
docker exec talk-to-doc-web ollama rm llama3.2:1b

# Opción 2: Eliminar todo el volumen (todos los modelos)
docker volume rm talk-to-doc-ollama-models
```

**Nota**: Si eliminas el volumen, el modelo se descargará nuevamente en el próximo inicio con LLM habilitado.

## 🐛 Troubleshooting

### Problema: Ollama no inicia

**Síntomas**: El contenedor no arranca o muestra error "Ollama failed to start"

**Solución 1**: Aumentar memoria del contenedor
```bash
# Docker Desktop → Settings → Resources → Memory
# Aumentar a mínimo 4GB
```

**Solución 2**: Verificar logs
```bash
docker logs talk-to-doc-web
```

### Problema: Descarga de modelo muy lenta

**Síntomas**: "Downloading model..." se queda pegado

**Solución 1**: Esperar - puede tomar 5-10 minutos dependiendo de tu conexión

**Solución 2**: Verificar progreso
```bash
# En otra terminal, monitorear logs
docker logs -f talk-to-doc-web
```

**Solución 3**: Usar modelo más pequeño
```yaml
- LLM_MODEL=llama3.2:1b  # El más pequeño (1.3GB)
```

### Problema: Error "Cannot connect to Ollama"

**Síntomas**: Aplicación funciona pero LLM no procesa

**Diagnóstico**:
```bash
# Verificar que Ollama esté corriendo dentro del contenedor
docker exec talk-to-doc-web curl http://localhost:11434/api/version

# Debería retornar: {"version":"0.x.x"}
```

**Solución**: Reiniciar contenedor
```bash
docker restart talk-to-doc-web
```

### Problema: "Model not found"

**Síntomas**: Error "model 'llama3.2:1b' not found"

**Solución**: Descargar modelo manualmente
```bash
# Ejecutar dentro del contenedor
docker exec talk-to-doc-web ollama pull llama3.2:1b
```

### Problema: Contenedor usa mucha memoria

**Síntomas**: Docker Desktop muestra alto uso de RAM

**Causas**:
- Ollama carga el modelo en RAM cuando se usa
- El modelo permanece en RAM por 5 minutos después del último uso

**Solución 1**: Usar modelo más pequeño
```yaml
- LLM_MODEL=llama3.2:1b  # Solo 1.3GB en RAM
```

**Solución 2**: Deshabilitar LLM temporalmente
```yaml
- ENABLE_LLM_POSTPROCESSING=false
```

**Solución 3**: Ajustar memoria de Ollama (avanzado)
```bash
# Agregar variable de entorno en docker-compose.web.yml
- OLLAMA_MAX_LOADED_MODELS=1
- OLLAMA_NUM_PARALLEL=1
```

## 📈 Monitoreo

### Ver Logs en Tiempo Real

```bash
# Todos los logs
docker logs -f talk-to-doc-web

# Solo logs de Ollama
docker logs talk-to-doc-web 2>&1 | grep -i ollama

# Solo logs de LLM post-processing
docker logs talk-to-doc-web 2>&1 | grep -i "LLM post"
```

### Estadísticas de Ollama

```bash
# Modelos instalados
docker exec talk-to-doc-web ollama list

# Información del modelo
docker exec talk-to-doc-web ollama show llama3.2:1b
```

## 🔄 Actualización de Modelos

### Actualizar a Versión Más Nueva

```bash
# 1. Descargar nueva versión
docker exec talk-to-doc-web ollama pull llama3.2:1b

# 2. Reiniciar contenedor
docker restart talk-to-doc-web
```

### Cambiar a Otro Modelo

```bash
# 1. Editar docker-compose.web.yml
- LLM_MODEL=phi3:mini  # Nuevo modelo

# 2. Reconstruir y ejecutar
bash docker-build-web.sh
bash docker-run-web.sh
```

El nuevo modelo se descargará automáticamente en el primer inicio.

## 💡 Tips y Best Practices

### 1. Desarrollo vs Producción

**Desarrollo** (`bash docker-run-web-dev.sh`):
```yaml
- ENABLE_LLM_POSTPROCESSING=false  # Deshabilitado para desarrollo rápido
- LLM_MODEL=llama3.2:1b  # Si lo habilitas, usa el más pequeño
```

**Producción** (`bash docker-run-web.sh`):
```yaml
- ENABLE_LLM_POSTPROCESSING=true  # Habilitado
- LLM_MODEL=llama3.2:3b  # Puedes usar uno más grande
```

### 2. Optimización de Rendimiento

- **Usar llama3.2:1b** si priorizas velocidad
- **Usar llama3.2:3b** si priorizas calidad
- **No usar modelos >4GB** en contenedores con RAM limitada

### 3. Gestión de Espacio en Disco

```bash
# Ver cuánto espacio usan los volúmenes
docker system df -v | grep ollama

# Limpiar modelos no usados
docker exec talk-to-doc-web ollama rm <modelo-viejo>
```

### 4. Backup de Modelos

Si quieres hacer backup del volumen de modelos:

```bash
# Crear backup
docker run --rm -v talk-to-doc-ollama-models:/data -v $(pwd):/backup \
  alpine tar czf /backup/ollama-models-backup.tar.gz /data

# Restaurar backup
docker run --rm -v talk-to-doc-ollama-models:/data -v $(pwd):/backup \
  alpine tar xzf /backup/ollama-models-backup.tar.gz -C /
```

## 🔍 Debugging Avanzado

### Ejecutar Ollama Manualmente

```bash
# Entrar al contenedor
docker exec -it talk-to-doc-web bash

# Probar Ollama
ollama list
ollama pull llama3.2:1b
ollama run llama3.2:1b "Hola, ¿cómo estás?"
```

### Inspeccionar Volumen

```bash
# Ver contenido del volumen de modelos
docker run --rm -v talk-to-doc-ollama-models:/data alpine ls -lah /data
```

### Health Check Manual

```bash
# Verificar que todo esté funcionando
docker exec talk-to-doc-web curl http://localhost:11434/api/version
docker exec talk-to-doc-web curl http://localhost:8082/api/health
```

## 📚 Referencias

- **Ollama Oficial**: https://ollama.com
- **Modelos Disponibles**: https://ollama.com/library
- **Docker Docs**: https://docs.docker.com
- **Talk to Doc LLM Guide**: `LLM_POSTPROCESSING_GUIDE.md`

## ❓ FAQ

**P: ¿Necesito instalar Ollama en mi máquina?**
R: No, Ollama está incluido en el contenedor Docker.

**P: ¿Puedo usar GPU en Docker?**
R: Sí, pero requiere configuración adicional (NVIDIA Container Toolkit). Ver documentación oficial de Docker.

**P: ¿Los modelos se descargan cada vez?**
R: No, se guardan en un volumen persistente. Solo se descargan una vez.

**P: ¿Puedo usar múltiples modelos?**
R: Sí, puedes descargarlos manualmente con `ollama pull` pero solo uno estará activo a la vez (configurado en LLM_MODEL).

**P: ¿Funciona sin internet después de la descarga?**
R: Sí, una vez descargado el modelo, funciona completamente offline.

**P: ¿Cuánto espacio necesito?**
R: Mínimo 5GB libres (Whisper + Ollama + modelos).

---

**Última actualización**: 19 de Noviembre 2025
**Versión**: Talk to Doc v1.1.0 con Ollama integrado
