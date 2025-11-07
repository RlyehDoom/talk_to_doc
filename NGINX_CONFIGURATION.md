# Nginx Configuration for Talk to Doc Production Deployment

This guide explains how to configure Nginx as a reverse proxy for Talk to Doc in production, serving the application at:
- Application (Frontend + API): `/talk-to-doc/`
- API endpoints will be: `/talk-to-doc/api/*`

## Prerequisites

1. Talk to Doc container running with `docker-compose.production.yml`
2. Nginx installed on the production server
3. Environment variables configured in `.env` file

## Step 1: Configure Environment Variables

Create or edit your `.env` file for production:

```bash
# Reverse Proxy Configuration
API_ROOT_PATH=/talk-to-doc

# Whisper Configuration
WHISPER_MODEL_SIZE=medium
WHISPER_DEVICE=cpu
WHISPER_LANGUAGE=es

# Other configurations
HOST_PORT=8082
LOG_LEVEL=INFO
```

## Step 2: Nginx Configuration

Add this configuration to your Nginx server block (e.g., `/etc/nginx/sites-available/default` or `/etc/nginx/conf.d/talk-to-doc.conf`):

```nginx
server {
    listen 80;
    server_name your-domain.com;  # Replace with your actual domain

    # ================================================================
    # Talk to Doc Application (Frontend + API)
    # ================================================================
    location /talk-to-doc/ {
        proxy_pass http://localhost:8082/;

        # Essential proxy headers
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;

        # For WebSocket support (if needed)
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";

        # Timeouts (increase for long transcription requests)
        proxy_connect_timeout 300s;
        proxy_send_timeout 300s;
        proxy_read_timeout 300s;

        # File upload size limit (match API_MAX_UPLOAD_SIZE_MB)
        client_max_body_size 100M;
    }
}
```

## Step 3: Understanding the Routes

With `API_ROOT_PATH=/talk-to-doc` configured, your application will be available at:

- **Frontend**: `http://your-domain.com/talk-to-doc/`
- **API Health**: `http://your-domain.com/talk-to-doc/api/health`
- **API Upload**: `http://your-domain.com/talk-to-doc/api/upload`
- **API Docs**: `http://your-domain.com/talk-to-doc/docs`

Note: The `/api/` prefix is already part of FastAPI's configuration (defined in `api_settings.api_prefix`), so you don't need to add it to the Nginx location.

## Step 4: Start/Restart Services

```bash
# Start Talk to Doc container
docker compose -f docker-compose.production.yml up -d

# Test Nginx configuration
sudo nginx -t

# Reload Nginx
sudo systemctl reload nginx

# Or restart if configuration changed significantly
sudo systemctl restart nginx
```

## Step 5: Verify Installation

Test the endpoints:

```bash
# Health check (should return JSON with "status":"healthy")
curl http://your-domain.com/talk-to-doc/api/health

# API documentation
curl http://your-domain.com/talk-to-doc/docs

# Frontend (should return HTML)
curl http://your-domain.com/talk-to-doc/
```

## Troubleshooting

### 1. 502 Bad Gateway

**Cause**: Nginx can't connect to the backend container.

**Solution**:
```bash
# Check if container is running
docker ps | grep talk-to-doc

# Check container logs
docker logs talk-to-doc

# Verify port 8082 is listening
netstat -tlnp | grep 8082
```

### 2. Health Check Fails

**Problem**: `/talk-to-doc/api/health` returns 404

**Solution**: Make sure `API_ROOT_PATH=/talk-to-doc` is set in your `.env` file

**Verify**:
```bash
# Check inside container
docker exec talk-to-doc env | grep ROOT_PATH

# Should show: API_ROOT_PATH=/talk-to-doc
```

### 3. Frontend Assets Not Loading (404 errors for JS/CSS)

**Cause**: Frontend build might not have correct base path.

**Temporary Solution**: Access frontend directly at `http://your-domain.com:8082/`

**Proper Solution**: Build frontend with base path:
```bash
# In web/frontend/vite.config.ts, add:
base: '/talk-to-doc/',

# Rebuild frontend
npm run build
```

### 4. CORS Errors

**Cause**: Frontend (at `/talk-to-doc`) trying to access API but CORS not configured.

**Solution**: Update `docker-compose.production.yml`:
```yaml
- API_CORS_ORIGINS=http://your-domain.com,http://your-domain.com/talk-to-doc
```

## SSL/HTTPS Configuration

For production, always use HTTPS. Here's a basic SSL configuration:

```nginx
server {
    listen 80;
    server_name your-domain.com;
    return 301 https://$server_name$request_uri;
}

server {
    listen 443 ssl http2;
    server_name your-domain.com;

    ssl_certificate /path/to/your/certificate.crt;
    ssl_certificate_key /path/to/your/private.key;

    # ... (same location blocks as above)
}
```

## Monitoring

Add logging to monitor API usage:

```nginx
# In your location block
location /talk-to-doc/ {
    access_log /var/log/nginx/talk-to-doc.access.log;
    error_log /var/log/nginx/talk-to-doc.error.log;

    # ... rest of configuration
}
```

Monitor logs:
```bash
# Watch access logs
tail -f /var/log/nginx/talk-to-doc.access.log

# Watch error logs
tail -f /var/log/nginx/talk-to-doc.error.log

# Watch Docker container logs
docker logs -f talk-to-doc
```

## Security Best Practices

1. **Rate Limiting**: Add rate limiting to prevent abuse
```nginx
limit_req_zone $binary_remote_addr zone=api_limit:10m rate=10r/s;

location /talk-to-doc/ {
    limit_req zone=api_limit burst=20 nodelay;
    # ... rest of config
}
```

2. **IP Whitelisting** (optional): Restrict access to specific IPs
```nginx
location /talk-to-doc/docs {
    allow 192.168.1.0/24;  # Your office network
    deny all;
    # ... rest of config
}
```

3. **Disable Documentation** in production:
```bash
# In .env
API_ENABLE_DOCS=false
```

## Quick Reference

### URLs in Production

| Service | URL | Description |
|---------|-----|-------------|
| Frontend | `http://your-domain.com/talk-to-doc/` | React application |
| Health Check | `http://your-domain.com/talk-to-doc/api/health` | Server health status |
| Upload | `http://your-domain.com/talk-to-doc/api/upload` | File upload endpoint |
| Transcribe | `http://your-domain.com/talk-to-doc/api/transcribe/{file_id}` | Transcription endpoint |
| Reports | `http://your-domain.com/talk-to-doc/api/reports` | Report generation endpoint |
| API Docs | `http://your-domain.com/talk-to-doc/docs` | Swagger UI (if enabled) |

### Environment Variables for Production

```bash
# Reverse Proxy
API_ROOT_PATH=/talk-to-doc

# Whisper
WHISPER_MODEL_SIZE=medium
WHISPER_DEVICE=cpu
WHISPER_LANGUAGE=es

# API
HOST_PORT=8082
API_ENABLE_DOCS=false
API_CORS_ORIGINS=https://your-domain.com,https://your-domain.com/talk-to-doc

# Logging
LOG_LEVEL=INFO
LOG_FORMAT=json
```
