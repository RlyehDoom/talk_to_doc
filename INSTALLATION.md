# Talk to Doc - Production Installation Guide

This guide explains how to install Talk to Doc on a remote Linux server using the pre-built Docker image from Docker Hub.

## Prerequisites

- Linux server (Ubuntu 20.04+, Debian 11+, CentOS 8+, or similar)
- Docker Engine 20.10+ installed
- Docker Compose v2.0+ installed
- 4GB+ RAM (8GB+ recommended for medium model)
- 10GB+ free disk space
- Internet connection for initial setup

## Quick Installation (Automated)

The automated installation script is **fully autonomous** and handles everything from dependencies to web server configuration.

### Option 1: One-Line Install (Recommended)

```bash
curl -fsSL https://raw.githubusercontent.com/RlyehDoom/talk_to_doc/main/install-production.sh | sudo bash
```

### Option 2: Download and Install

```bash
# Download installation script
wget https://raw.githubusercontent.com/RlyehDoom/talk_to_doc/main/install-production.sh

# Make executable
chmod +x install-production.sh

# Run installer
sudo bash install-production.sh
```

### What the Automated Installer Does

The script performs a **complete production-ready installation**:

**System Detection & Dependencies:**
- ✅ Detects OS (Ubuntu, Debian, CentOS, RHEL)
- ✅ Installs Docker and Docker Compose (if not already installed)
- ✅ Starts and enables Docker daemon

**Application Setup:**
- ✅ Pulls the latest image from Docker Hub (`rlyehdoom/talk-to-doc-web:latest`)
- ✅ Creates directory structure (`/opt/talk-to-doc`)
- ✅ Generates optimized configuration files
- ✅ Configures automatic CORS for the server's IP and hostname
- ✅ Starts Docker container on localhost:8082 (not exposed to internet)

**Web Server Configuration:**
- ✅ Generates Nginx location directives at `/opt/talk-to-doc/nginx-locations.conf`
- ✅ Provides instructions for integrating with existing Nginx configuration
- ✅ Configures appropriate timeouts for long transcriptions (600s)
- ✅ Sets up health check endpoint

**Security & Networking:**
- ✅ Binds Docker container to localhost only (127.0.0.1:8082)
- ✅ No direct internet exposure - requires Nginx reverse proxy
- ✅ Uses namespaced paths to avoid conflicts: `/talk-to-doc` and `/talk-to-doc-api`

**Verification & Health Checks:**
- ✅ Starts the service with Docker Compose
- ✅ Waits for container to become healthy
- ✅ Container accessible at `http://localhost:8082`

### Configure Nginx (Required)

After installation, you **must configure Nginx** to make the application accessible:

**Option 1: Include the generated configuration file**

Edit your existing Nginx server block:
```bash
sudo nano /etc/nginx/sites-available/your-site
```

Add this line inside the `server { }` block:
```nginx
include /opt/talk-to-doc/nginx-locations.conf;
```

**Option 2: Copy the location blocks manually**

View the generated configuration:
```bash
cat /opt/talk-to-doc/nginx-locations.conf
```

Copy the `location` blocks into your existing Nginx configuration.

**Reload Nginx:**
```bash
sudo nginx -t
sudo systemctl reload nginx
```

### Access After Nginx Configuration

Once Nginx is configured, access Talk to Doc at:
```
https://YOUR_DOMAIN/talk-to-doc
https://YOUR_DOMAIN/talk-to-doc-api/health
```

**Example:**
```
https://joselusyr.com/talk-to-doc
https://joselusyr.com/talk-to-doc-api/health
```

**Note:** The application uses namespaced paths to avoid conflicts with other applications on the same server.

---

## Manual Installation

If you prefer manual installation or need more control:

### 1. Install Docker

#### Ubuntu/Debian

```bash
# Update package list
sudo apt-get update

# Install Docker
curl -fsSL https://get.docker.com -o get-docker.sh
sudo sh get-docker.sh

# Start Docker
sudo systemctl start docker
sudo systemctl enable docker

# Add your user to docker group (optional)
sudo usermod -aG docker $USER
# Log out and back in for this to take effect
```

#### CentOS/RHEL

```bash
# Install Docker
sudo yum install -y yum-utils
sudo yum-config-manager --add-repo https://download.docker.com/linux/centos/docker-ce.repo
sudo yum install -y docker-ce docker-ce-cli containerd.io docker-compose-plugin

# Start Docker
sudo systemctl start docker
sudo systemctl enable docker
```

### 2. Verify Docker Installation

```bash
docker --version
docker compose version
```

### 3. Create Application Directory

```bash
# Create directory structure
sudo mkdir -p /opt/talk-to-doc
cd /opt/talk-to-doc

# Create data directories
sudo mkdir -p data/uploads
sudo mkdir -p logs
```

### 4. Download Configuration Files

```bash
# Download docker-compose.yml
sudo curl -fsSL https://raw.githubusercontent.com/RlyehDoom/talk_to_doc/main/docker-compose.production.yml \
  -o docker-compose.yml

# Download environment template
sudo curl -fsSL https://raw.githubusercontent.com/RlyehDoom/talk_to_doc/main/.env.production \
  -o .env
```

### 5. Configure Environment

Edit the `.env` file:

```bash
sudo nano .env
```

**Minimum required changes:**

```env
# Change to your server's domain or IP
CORS_ORIGINS=https://yourdomain.com

# Optional: Change port if 8082 is in use
HOST_PORT=8082

# Optional: Increase model size for better accuracy
WHISPER_MODEL_SIZE=medium
```

### 6. Pull and Start

```bash
# Pull the image
sudo docker compose pull

# Start the service
sudo docker compose up -d

# Check status
sudo docker compose ps

# View logs
sudo docker compose logs -f
```

### 7. Verify Installation

```bash
# Check health status
docker inspect talk-to-doc --format='{{.State.Health.Status}}'
# Should output: healthy

# Test API
curl http://localhost:8082/api/health
# Should return: {"status":"healthy",...}

# Access web interface
# Open in browser: http://your-server-ip:8082
```

---

## Post-Installation Configuration

### Configure Firewall

> **Note:** If you used the automated installation script, firewall rules are already configured. This section is only needed for manual installations.

The automated installer configures HTTP and HTTPS ports. For manual setup:

```bash
# UFW (Ubuntu/Debian)
sudo ufw allow 80/tcp   # HTTP
sudo ufw allow 443/tcp  # HTTPS
sudo ufw reload

# Firewalld (CentOS/RHEL)
sudo firewall-cmd --permanent --add-service=http
sudo firewall-cmd --permanent --add-service=https
sudo firewall-cmd --reload
```

**Note:** Port 8082 is bound to 127.0.0.1 (localhost only) and accessed via Nginx, so it doesn't need firewall rules.

### Setup Reverse Proxy (Recommended)

> **Note:** If you used the automated installation script, Nginx is already configured to serve the application at `/talk-to-doc`. This section is only needed for manual installations or custom configurations.

For production, use a reverse proxy with HTTPS:

#### Nginx Example

The automated installer already created the configuration at `/etc/nginx/sites-available/talk-to-doc`. To customize or setup manually:

```bash
# Install Nginx (if not already installed)
sudo apt-get install -y nginx certbot python3-certbot-nginx
```

Edit or create Nginx configuration: `/etc/nginx/sites-available/talk-to-doc`

```nginx
server {
    listen 80;
    server_name talktodoc.yourdomain.com;

    client_max_body_size 100M;

    location / {
        proxy_pass http://localhost:8082;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection 'upgrade';
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_cache_bypass $http_upgrade;

        # Increase timeouts for long-running transcriptions
        proxy_connect_timeout 600;
        proxy_send_timeout 600;
        proxy_read_timeout 600;
        send_timeout 600;
    }
}
```

Enable and setup SSL:

```bash
# Enable site
sudo ln -s /etc/nginx/sites-available/talk-to-doc /etc/nginx/sites-enabled/

# Test configuration
sudo nginx -t

# Reload Nginx
sudo systemctl reload nginx

# Get SSL certificate
sudo certbot --nginx -d talktodoc.yourdomain.com
```

Update `.env`:

```env
CORS_ORIGINS=https://talktodoc.yourdomain.com
```

Restart Talk to Doc:

```bash
cd /opt/talk-to-doc
sudo docker compose restart
```

### Setup Systemd Service (Optional)

Create `/etc/systemd/system/talk-to-doc.service`:

```ini
[Unit]
Description=Talk to Doc Service
Requires=docker.service
After=docker.service

[Service]
Type=oneshot
RemainAfterExit=yes
WorkingDirectory=/opt/talk-to-doc
ExecStart=/usr/bin/docker compose up -d
ExecStop=/usr/bin/docker compose down
TimeoutStartSec=0

[Install]
WantedBy=multi-user.target
```

Enable and start:

```bash
sudo systemctl enable talk-to-doc
sudo systemctl start talk-to-doc
```

---

## Maintenance

### Update to Latest Version

```bash
cd /opt/talk-to-doc

# Pull latest image
sudo docker compose pull

# Restart with new image
sudo docker compose up -d

# View logs
sudo docker compose logs -f
```

### Backup Data

```bash
# Backup uploaded files and generated reports
sudo tar -czf talk-to-doc-backup-$(date +%Y%m%d).tar.gz \
  /opt/talk-to-doc/data \
  /opt/talk-to-doc/.env

# Copy backup to safe location
sudo mv talk-to-doc-backup-*.tar.gz /backup/
```

### View Logs

```bash
# Real-time logs
sudo docker compose logs -f

# Last 100 lines
sudo docker compose logs --tail=100

# Specific service
sudo docker compose logs talk-to-doc
```

### Restart Service

```bash
cd /opt/talk-to-doc
sudo docker compose restart
```

### Stop Service

```bash
cd /opt/talk-to-doc
sudo docker compose down
```

### Clean Up Disk Space

```bash
# Remove old uploaded files (optional)
sudo find /opt/talk-to-doc/data/uploads -type f -mtime +30 -delete

# Prune Docker system
sudo docker system prune -a --volumes
```

---

## Troubleshooting

### Service Won't Start

```bash
# Check Docker status
sudo systemctl status docker

# Check logs
sudo docker compose logs

# Check port conflicts
sudo netstat -tulpn | grep 8082
```

### Can't Access Web Interface

1. Check firewall rules
2. Verify service is running: `docker compose ps`
3. Check health: `docker inspect talk-to-doc --format='{{.State.Health.Status}}'`
4. Review CORS settings in `.env`

### Transcription is Slow

1. **Use better hardware**: CPU transcription is slow
2. **Reduce model size**: Change `WHISPER_MODEL_SIZE=base` for faster processing
3. **Enable GPU**: If you have NVIDIA GPU, set `ENABLE_GPU=true` and `WHISPER_DEVICE=cuda`

### Out of Memory

1. Reduce model size: `WHISPER_MODEL_SIZE=base` or `tiny`
2. Add swap space
3. Upgrade server RAM
4. Add resource limits in `docker-compose.yml`

### Permission Denied Errors

```bash
# Fix permissions
sudo chown -R $USER:$USER /opt/talk-to-doc
sudo chmod -R 755 /opt/talk-to-doc/data
sudo chmod -R 755 /opt/talk-to-doc/logs
```

---

## Uninstallation

```bash
# Stop and remove containers
cd /opt/talk-to-doc
sudo docker compose down -v

# Remove application directory
sudo rm -rf /opt/talk-to-doc

# Remove Docker image
sudo docker rmi rlyehdoom/talk-to-doc-web:latest

# Remove Nginx config (if configured)
sudo rm /etc/nginx/sites-enabled/talk-to-doc
sudo rm /etc/nginx/sites-available/talk-to-doc
sudo systemctl reload nginx
```

---

## Getting Help

- **Documentation**: See `CLAUDE.md` and `README.md`
- **Issues**: https://github.com/RlyehDoom/talk_to_doc/issues
- **Logs**: Check `/opt/talk-to-doc/logs/`

---

## Security Recommendations

⚠️ **IMPORTANT**: This application has NO built-in authentication!

**For production use:**

1. ✅ Use HTTPS (setup reverse proxy with SSL)
2. ✅ Configure CORS properly (don't use `*`)
3. ✅ Add authentication (via reverse proxy, VPN, or custom middleware)
4. ✅ Use firewall rules to restrict access
5. ✅ Don't expose port 8082 directly to the internet
6. ✅ Regular backups of data directory
7. ✅ Monitor logs for suspicious activity
8. ✅ Keep Docker and the image updated

---

## Next Steps

1. Access your installation: `http://your-server-ip:8082`
2. Upload a medical audio file
3. Review the transcription
4. Generate and download the report
5. Configure professional name and details in the system settings

Enjoy using Talk to Doc! 🎉
