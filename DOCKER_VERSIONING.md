# Docker Image Versioning Guide

Esta guía explica cómo usar etiquetas/labels personalizados para las imágenes Docker de Talk to Doc.

---

## 📦 Scripts Disponibles

### 1. `docker-publish-web.sh` - Construir y Publicar

Construye la imagen Docker y la publica en Docker Hub con una etiqueta específica.

### 2. `docker-update-production.sh` - Actualizar Producción

Descarga una imagen específica de Docker Hub y actualiza el servidor de producción.

---

## 🚀 Uso Básico

### Publicar una Nueva Versión

#### Opción 1: Con etiqueta específica (Recomendado)

```bash
# Publicar versión específica
bash docker-publish-web.sh v1.2.0

# El script preguntará si también quieres etiquetar como 'latest'
# Also tag and push as 'latest'? (y/N): n

# Resultado (si se responde 'n'):
#   - rlyehdoom/talk-to-doc-web:v1.2.0

# Resultado (si se responde 'y'):
#   - rlyehdoom/talk-to-doc-web:v1.2.0
#   - rlyehdoom/talk-to-doc-web:latest
```

#### Opción 2: Solo 'latest'

```bash
# Publicar solo como latest
bash docker-publish-web.sh latest

# O simplemente ejecutar sin argumentos y presionar Enter
bash docker-publish-web.sh
# (prompt) Enter version tag (or press Enter for 'latest'): [Enter]
```

#### Opción 3: Interactivo (Prompt)

```bash
# Ejecutar sin argumentos - pedirá la etiqueta
bash docker-publish-web.sh

# (prompt) Enter version tag (or press Enter for 'latest'): v2.0.0
# Continúa con confirmación...
```

---

### Actualizar Servidor de Producción

#### Opción 1: Versión específica

```bash
# Descargar y desplegar versión específica
bash docker-update-production.sh v1.2.0

# Descarga: rlyehdoom/talk-to-doc-web:v1.2.0
```

#### Opción 2: Latest (Default)

```bash
# Descargar y desplegar última versión
bash docker-update-production.sh

# O explícitamente:
bash docker-update-production.sh latest

# Descarga: rlyehdoom/talk-to-doc-web:latest
```

---

## 📋 Esquemas de Versionado Recomendados

### Semantic Versioning (SemVer)

```bash
# Major.Minor.Patch
bash docker-publish-web.sh v1.0.0    # Primera versión estable
bash docker-publish-web.sh v1.0.1    # Bug fix
bash docker-publish-web.sh v1.1.0    # Nueva funcionalidad
bash docker-publish-web.sh v2.0.0    # Cambio breaking
```

### Basado en Fecha

```bash
# YYYY-MM-DD
bash docker-publish-web.sh 2025-11-20
bash docker-publish-web.sh 2025-11-21
```

### Basado en Funcionalidad

```bash
# feature-name
bash docker-publish-web.sh deepgram-integration
bash docker-publish-web.sh no-whisper-v1
bash docker-publish-web.sh production-ready
```

### Basado en Git

```bash
# Usar commit SHA
COMMIT_SHA=$(git rev-parse --short HEAD)
bash docker-publish-web.sh $COMMIT_SHA

# O tag de git
GIT_TAG=$(git describe --tags)
bash docker-publish-web.sh $GIT_TAG
```

---

## 🔄 Flujo de Trabajo Completo

### Desarrollo → Staging → Producción

```bash
# 1. Desarrollador: Build y test local
docker build -f Dockerfile.web --target production -t talk-to-doc-web:dev .
docker run -d -p 8082:8082 talk-to-doc-web:dev
# Test...

# 2. Desarrollador: Publicar versión staging
bash docker-publish-web.sh v1.2.0-rc1

# 3. Staging: Desplegar versión RC
bash docker-update-production.sh v1.2.0-rc1
# Test en staging...

# 4. Desarrollador: Publicar versión final
bash docker-publish-web.sh v1.2.0
# Esto también actualiza 'latest'

# 5. Producción: Desplegar versión estable
bash docker-update-production.sh v1.2.0
# O usar latest:
# bash docker-update-production.sh latest
```

---

## 🎯 Casos de Uso Específicos

### Rollback a Versión Anterior

```bash
# Si la versión v1.2.0 tiene problemas, volver a v1.1.0
bash docker-update-production.sh v1.1.0
```

### Testing de Versión Específica

```bash
# Descargar versión específica sin afectar producción
docker pull rlyehdoom/talk-to-doc-web:v1.2.0-beta

# Ejecutar en puerto diferente para testing
docker run -d -p 8083:8082 --name testing rlyehdoom/talk-to-doc-web:v1.2.0-beta
```

### Publicar Versión de Hotfix

```bash
# Fix crítico en producción
git checkout main
git pull
# ... hacer fix ...
git commit -m "Hotfix: Critical bug"
git tag v1.1.1

# Publicar inmediatamente
bash docker-publish-web.sh v1.1.1

# Desplegar en producción
bash docker-update-production.sh v1.1.1
```

---

## 📊 Verificar Versiones Disponibles

### Listar imágenes locales

```bash
docker images | grep talk-to-doc-web

# Resultado:
# rlyehdoom/talk-to-doc-web   v1.2.0    abc123  1.19GB
# rlyehdoom/talk-to-doc-web   latest    abc123  1.19GB
# rlyehdoom/talk-to-doc-web   v1.1.0    def456  1.20GB
```

### Verificar en Docker Hub

```bash
# Ver tags disponibles en Docker Hub
docker search rlyehdoom/talk-to-doc-web --limit 1

# O visitar: https://hub.docker.com/r/rlyehdoom/talk-to-doc-web/tags
```

### Ver versión en ejecución

```bash
# Inspeccionar contenedor en ejecución
docker inspect talk-to-doc-web | grep Image

# Ver logs de startup (muestra versión)
docker logs talk-to-doc-web | grep "version"
```

---

## ⚙️ Configuración Avanzada

### Usar Username Diferente de Docker Hub

```bash
# Opción 1: Variable de entorno
export DOCKER_USERNAME=miusuario
bash docker-publish-web.sh v1.0.0

# Opción 2: Editar scripts
# Cambiar línea en docker-publish-web.sh y docker-update-production.sh:
# DOCKER_USERNAME="${DOCKER_USERNAME:-miusuario}"
```

### Automatización con CI/CD

```yaml
# .github/workflows/publish.yml
name: Publish Docker Image
on:
  push:
    tags:
      - 'v*'

jobs:
  publish:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2

      - name: Get version from tag
        id: version
        run: echo "VERSION=${GITHUB_REF#refs/tags/}" >> $GITHUB_OUTPUT

      - name: Publish to Docker Hub
        env:
          DOCKER_USERNAME: ${{ secrets.DOCKER_USERNAME }}
        run: bash docker-publish-web.sh ${{ steps.version.outputs.VERSION }}
```

---

## 🛡️ Mejores Prácticas

### ✅ DO (Hacer)

1. **Usar etiquetas semánticas**: `v1.2.0` en lugar de `myversion`
2. **Etiquetar todos los releases**: Nunca confiar solo en `latest`
3. **Documentar cambios**: Mantener CHANGELOG.md actualizado
4. **Testing antes de publicar**: Probar imagen localmente primero
5. **Rollback plan**: Mantener versiones anteriores disponibles

### ❌ DON'T (No Hacer)

1. **No reusar etiquetas**: Una vez publicado `v1.0.0`, no volver a publicar con el mismo tag
2. **No usar `latest` en producción sin supervisión**: Siempre saber qué versión está corriendo
3. **No eliminar versiones antiguas inmediatamente**: Mantener al menos 2-3 versiones para rollback
4. **No publicar sin confirmar**: El script pide confirmación por una razón

---

## 📝 Logs y Debugging

### Ver logs detallados durante publicación

```bash
# El script ya muestra output detallado, pero si necesitas más:
set -x  # Enable bash debug mode
bash docker-publish-web.sh v1.0.0
set +x  # Disable debug mode
```

### Verificar que la imagen se publicó correctamente

```bash
# Después de publicar
docker pull rlyehdoom/talk-to-doc-web:v1.0.0

# Verificar tamaño y metadata
docker inspect rlyehdoom/talk-to-doc-web:v1.0.0 | grep -A 10 "Size"
```

---

## 🎉 Ejemplo Completo: Release v1.3.0

```bash
# 1. Verificar estado del código
git status
git pull origin main

# 2. Actualizar versión en documentación
echo "v1.3.0" > VERSION.txt
git add VERSION.txt
git commit -m "Bump version to v1.3.0"

# 3. Crear tag de git
git tag -a v1.3.0 -m "Release v1.3.0: Removed Whisper/Ollama from container"
git push origin v1.3.0

# 4. Publicar imagen Docker
bash docker-publish-web.sh v1.3.0
# Confirm: y

# Salida:
# ========================================
#   Talk to Doc Web - Docker Hub Publisher
# ========================================
#
# Using version tag from argument: v1.3.0
#
# Configuration:
#   Docker Hub user: rlyehdoom
#   Image name:      talk-to-doc-web
#   Full image:      rlyehdoom/talk-to-doc-web:v1.3.0
#   Also tagging as: rlyehdoom/talk-to-doc-web:latest
#
# Continue? (y/N): y
# [1/6] Checking Docker...
# ✓ Docker is running
#
# [2/6] Building production image...
# Building with tag: rlyehdoom/talk-to-doc-web:v1.3.0
# ...
# ✓ Build successful
# ✓ Image size: 1.19GB
#
# [3/6] Tagging as latest...
# ✓ Tagged as latest
#
# [4/6] Logging in to Docker Hub...
# ✓ Login successful
#
# [5/6] Pushing rlyehdoom/talk-to-doc-web:v1.3.0...
# ✓ Push successful
#
# [6/6] Pushing rlyehdoom/talk-to-doc-web:latest...
# ✓ Push successful
#
# ========================================
#   Publish Complete!
# ========================================
#
# 📦 Published images:
#    rlyehdoom/talk-to-doc-web:v1.3.0
#    rlyehdoom/talk-to-doc-web:latest
#
# 🌐 Docker Hub URL:
#    https://hub.docker.com/r/rlyehdoom/talk-to-doc-web
#
# Update production server:
#   bash docker-update-production.sh v1.3.0
#   # or use latest:
#   bash docker-update-production.sh

# 5. Actualizar producción
ssh production-server
cd /opt/talk-to-doc
bash docker-update-production.sh v1.3.0

# Salida:
# ========================================
#   Talk to Doc - Production Update
# ========================================
#
# Target image: rlyehdoom/talk-to-doc-web:v1.3.0
#
# [1/6] Checking Docker...
# ✓ Docker is running
#
# [2/5] Stopping existing container...
# ✓ Container stopped
#
# [3/5] Pulling image from Docker Hub...
# Image: rlyehdoom/talk-to-doc-web:v1.3.0
# Note: Docker will reuse cached layers and only download changes
# ✓ Image downloaded (cached layers reused)
# ✓ Image size: 1.19GB (ID: abc123456789)
#
# [4/5] Preparing environment...
# ✓ Directories ready
#
# [5/5] Starting container with image...
# ✓ Using .env.production for configuration
# ✓ Production environment variables loaded:
#    TRANSCRIPTION_SERVICE: deepgram
#    ENABLE_LLM_METADATA_EXTRACTION: true
# ✓ Container started
#
# ========================================
#   Update Complete!
# ========================================
#
# 🎉 Production server updated to: rlyehdoom/talk-to-doc-web:v1.3.0
#
# 📍 Application running at: http://localhost:8082
# 📊 API Documentation:      http://localhost:8082/docs
#
# Waiting for container to be healthy...
# ✓ Container is healthy and ready!

# 6. Verificar deployment
curl http://localhost:8082/api/health
docker logs talk-to-doc-web | head -20

# ¡Listo! v1.3.0 está en producción
```

---

## 📚 Referencias

- **Docker Hub**: https://hub.docker.com/r/rlyehdoom/talk-to-doc-web
- **Semantic Versioning**: https://semver.org/
- **Docker Best Practices**: https://docs.docker.com/develop/dev-best-practices/

---

**Última actualización**: 2025-11-20
**Versión actual**: v1.3.0 (sin Whisper/Ollama internos, 1.19GB)
