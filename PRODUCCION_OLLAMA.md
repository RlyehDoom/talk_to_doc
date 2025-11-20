# Configuración de Ollama para Producción

## Resumen de la Arquitectura

```
┌─────────────────────────────────────────────────────┐
│ SERVIDOR DE PRODUCCIÓN (Linux)                     │
│                                                     │
│  ┌────────────────────────┐                        │
│  │ Docker Container       │                        │
│  │ talk-to-doc-web        │                        │
│  │                        │                        │
│  │ Network: bridge        │                        │
│  │ (talk-to-doc-network)  │                        │
│  │                        │                        │
│  │ Conecta a:             │                        │
│  │ host.docker.internal   │────────┐               │
│  │ :11434                 │        │               │
│  └────────────────────────┘        │               │
│                                    │               │
│                                    ▼               │
│  ┌────────────────────────────────────┐            │
│  │ HOST (fuera del contenedor)        │            │
│  │                                    │            │
│  │ Ollama escuchando en:              │            │
│  │ 0.0.0.0:11434                      │            │
│  │ (todas las interfaces)             │            │
│  └────────────────────────────────────┘            │
└─────────────────────────────────────────────────────┘
```

## ✅ Configuración Actual (CORRECTA)

### 1. **Docker Compose: `extra_hosts`**

```yaml
# docker-compose.web.yml
web-app:
  extra_hosts:
    - "host.docker.internal:host-gateway"
```

**¿Qué hace esto?**
- Crea una entrada en `/etc/hosts` del contenedor
- Mapea `host.docker.internal` a la IP del host físico
- Funciona en **Linux, Windows y Mac**
- Permite que el contenedor acceda a servicios en el host

### 2. **Variables de Entorno: `.env.production`**

```bash
LLM_OLLAMA_URL=http://host.docker.internal:11434
LLM_METADATA_OLLAMA_URL=http://host.docker.internal:11434
```

**Por qué usar `host.docker.internal`:**
- ✅ Funciona en todos los sistemas operativos (gracias a `extra_hosts`)
- ✅ No depende de IPs que pueden cambiar
- ✅ Más portable y mantenible

### 3. **Red Docker: Bridge Personalizada**

```yaml
networks:
  talk-to-doc-network:
    driver: bridge
    name: talk-to-doc-network
```

**Características:**
- Red aislada para el contenedor
- **NO afecta** la conectividad con el host gracias a `extra_hosts`
- Mejor seguridad (red separada)

## ✅ Verificación de Conectividad (Local)

```
✅ host.docker.internal resuelve a: 192.168.65.254
✅ http://host.docker.internal:11434 - CONECTA (Status: 200)
✅ Ollama escuchando en 0.0.0.0:11434
```

## 🚀 Requisitos para Producción

### **OBLIGATORIO: Ollama debe escuchar en todas las interfaces**

En tu servidor de producción, verifica que Ollama esté configurado para aceptar conexiones externas:

#### **Opción 1: Variable de Entorno (Recomendado)**

```bash
# En el servidor de producción, antes de iniciar Ollama
export OLLAMA_HOST=0.0.0.0:11434

# Iniciar Ollama
ollama serve
```

#### **Opción 2: Servicio systemd (Linux)**

Edita el servicio de Ollama:

```bash
sudo systemctl edit ollama
```

Agrega:

```ini
[Service]
Environment="OLLAMA_HOST=0.0.0.0:11434"
```

Reinicia el servicio:

```bash
sudo systemctl daemon-reload
sudo systemctl restart ollama
```

#### **Verificar que Ollama escuche correctamente:**

```bash
# Linux
sudo netstat -tlnp | grep 11434

# Debería mostrar:
# tcp  0  0  0.0.0.0:11434  0.0.0.0:*  LISTEN  <pid>/ollama
```

**IMPORTANTE:** Si muestra `127.0.0.1:11434` en lugar de `0.0.0.0:11434`, el contenedor **NO podrá conectarse**.

## 🔒 Firewall (si aplica)

Si tienes un firewall activo en el servidor de producción:

### **UFW (Ubuntu/Debian):**

```bash
# Permitir conexiones al puerto 11434 desde localhost
sudo ufw allow from 172.16.0.0/12 to any port 11434 proto tcp
```

### **firewalld (CentOS/RHEL):**

```bash
# Permitir conexiones desde redes Docker
sudo firewall-cmd --permanent --zone=trusted --add-source=172.16.0.0/12
sudo firewall-cmd --reload
```

**Nota:** `172.16.0.0/12` incluye todas las redes privadas de Docker (172.16.x.x - 172.31.x.x)

## ✅ Prueba de Conectividad en Producción

Después de desplegar, verifica la conectividad desde el contenedor:

```bash
# Acceder al contenedor
docker exec -it talk-to-doc-web /bin/bash

# Probar conexión a Ollama
curl http://host.docker.internal:11434/api/tags
```

**Resultado esperado:** Lista de modelos JSON

Si falla:
1. ✅ Verifica que Ollama esté corriendo: `sudo systemctl status ollama`
2. ✅ Verifica que escuche en `0.0.0.0:11434`: `sudo netstat -tlnp | grep 11434`
3. ✅ Verifica el firewall: `sudo ufw status` o `sudo firewall-cmd --list-all`

## 🎯 Alternativas (si `extra_hosts` no funciona)

### **Opción 1: Usar la IP del host directamente**

```bash
# .env.production
LLM_OLLAMA_URL=http://192.168.1.100:11434  # IP real del servidor
LLM_METADATA_OLLAMA_URL=http://192.168.1.100:11434
```

**Desventaja:** Si la IP cambia, hay que actualizar la configuración.

### **Opción 2: Usar `network_mode: host`**

```yaml
# docker-compose.web.yml (NO RECOMENDADO)
web-app:
  network_mode: host
```

**Desventaja:** El contenedor comparte la red del host (menos seguro, conflictos de puertos).

## 📋 Checklist de Producción

Antes de desplegar, verifica:

- [ ] Ollama está instalado y corriendo en el host
- [ ] Ollama escucha en `0.0.0.0:11434` (no solo `127.0.0.1`)
- [ ] El modelo `gemma3n:e2b` está descargado: `ollama list`
- [ ] Firewall permite conexiones desde Docker (si aplica)
- [ ] Variables en `.env.production` están correctas
- [ ] `docker-compose.web.yml` tiene `extra_hosts` configurado

## 🚀 Comando de Despliegue

```bash
git pull
bash docker-update-production.sh
```

El script automáticamente:
1. ✅ Descarga la imagen desde Docker Hub
2. ✅ Carga variables de `.env.production`
3. ✅ Crea la red `talk-to-doc-network`
4. ✅ Configura `extra_hosts` para acceder al host
5. ✅ Inicia el contenedor

## ✅ Verificación Post-Despliegue

```bash
# Verificar que el contenedor esté healthy
docker ps --filter "name=talk-to-doc-web"

# Probar conectividad a Ollama desde el contenedor
docker exec talk-to-doc-web curl -s http://host.docker.internal:11434/api/tags | python -m json.tool

# Ver logs
docker logs talk-to-doc-web | grep -i "ollama\|metadata\|llm"
```

**Resultado esperado en los logs:**
```
✅ Connected to external Ollama at host.docker.internal:11434
✅ Model 'gemma3n:e2b' is already available
✅ LLM metadata extractor initialized model=gemma3n:e2b ollama_url=http://host.docker.internal:11434
```

## 🎉 Resumen

**SÍ, la configuración actual funcionará en producción** porque:

1. ✅ `extra_hosts: host.docker.internal:host-gateway` permite acceder al host desde el contenedor
2. ✅ La red bridge personalizada **NO interfiere** con esta conectividad
3. ✅ Ollama en el host (no en contenedor) es accesible si escucha en `0.0.0.0:11434`
4. ✅ Las variables de entorno se pasan correctamente a través de toda la cadena
5. ✅ Probado localmente con éxito total

**Solo asegúrate que en producción Ollama esté configurado para aceptar conexiones externas (`OLLAMA_HOST=0.0.0.0:11434`).**
