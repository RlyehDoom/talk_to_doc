#!/bin/bash
# Talk to Doc - Production Installation Script
# This script installs Talk to Doc from Docker Hub on a remote Linux server
# and configures Nginx to serve it at /talk-to-doc

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Configuration
DOCKER_IMAGE="rlyehdoom/talk-to-doc-web:latest"
APP_DIR="${APP_DIR:-/opt/talk-to-doc}"
DOCKER_COMPOSE_VERSION="v2.20.0"
NGINX_CONFIG_FILE="/etc/nginx/sites-available/talk-to-doc"
NGINX_ENABLED_FILE="/etc/nginx/sites-enabled/talk-to-doc"
GITHUB_REPO="RlyehDoom/talk_to_doc"

echo -e "${BLUE}"
echo "========================================"
echo "  Talk to Doc - Production Installer"
echo "  with Nginx Configuration"
echo "========================================"
echo -e "${NC}"
echo ""

# Function to print messages
print_info() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

print_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Check if running as root
if [ "$EUID" -ne 0 ]; then
    print_error "This script must be run as root for system-wide installation"
    print_info "Run with: sudo bash install-production.sh"
    exit 1
fi

# Detect OS
print_info "Detecting operating system..."
if [ -f /etc/os-release ]; then
    . /etc/os-release
    OS=$ID
    VERSION=$VERSION_ID
    print_success "Detected: $PRETTY_NAME"
else
    print_error "Cannot detect OS. This script supports Ubuntu, Debian, CentOS, and RHEL."
    exit 1
fi

# Check if Docker is installed
print_info "Checking Docker installation..."
if ! command -v docker &> /dev/null; then
    print_warning "Docker is not installed. Installing Docker..."
    if [[ "$OS" == "ubuntu" ]] || [[ "$OS" == "debian" ]]; then
        curl -fsSL https://get.docker.com -o get-docker.sh
        sh get-docker.sh
        rm get-docker.sh
        systemctl start docker
        systemctl enable docker
        print_success "Docker installed successfully"
    elif [[ "$OS" == "centos" ]] || [[ "$OS" == "rhel" ]]; then
        yum install -y yum-utils
        yum-config-manager --add-repo https://download.docker.com/linux/centos/docker-ce.repo
        yum install -y docker-ce docker-ce-cli containerd.io docker-compose-plugin
        systemctl start docker
        systemctl enable docker
        print_success "Docker installed successfully"
    else
        print_error "Automatic Docker installation not supported for this OS"
        echo "Please install Docker manually: https://docs.docker.com/engine/install/"
        exit 1
    fi
else
    print_success "Docker is installed: $(docker --version)"
fi

# Check if Docker Compose is available
print_info "Checking Docker Compose..."
if docker compose version &> /dev/null; then
    print_success "Docker Compose is installed: $(docker compose version)"
else
    print_error "Docker Compose is not available!"
    echo ""
    echo "Please install Docker Compose:"
    echo "  https://docs.docker.com/compose/install/"
    exit 1
fi

# Check if Docker daemon is running
print_info "Checking Docker daemon..."
if ! docker info &> /dev/null; then
    print_error "Docker daemon is not running!"
    echo ""
    echo "Starting Docker..."
    systemctl start docker
    systemctl enable docker
    sleep 3
    if ! docker info &> /dev/null; then
        print_error "Failed to start Docker daemon"
        exit 1
    fi
fi
print_success "Docker daemon is running"

# Check if Nginx is installed
print_info "Checking Nginx installation..."
if ! command -v nginx &> /dev/null; then
    print_warning "Nginx is not installed. Installing Nginx..."
    if [[ "$OS" == "ubuntu" ]] || [[ "$OS" == "debian" ]]; then
        apt-get update
        apt-get install -y nginx
        print_success "Nginx installed successfully"
    elif [[ "$OS" == "centos" ]] || [[ "$OS" == "rhel" ]]; then
        yum install -y nginx
        print_success "Nginx installed successfully"
    else
        print_error "Automatic Nginx installation not supported for this OS"
        echo "Please install Nginx manually"
        exit 1
    fi
else
    print_success "Nginx is installed: $(nginx -v 2>&1)"
fi

# Start and enable Nginx
print_info "Starting Nginx service..."
systemctl start nginx 2>/dev/null || true
systemctl enable nginx
print_success "Nginx is running"

# Get server IP/hostname
print_info "Detecting server address..."
SERVER_IP=$(hostname -I | awk '{print $1}')
SERVER_HOSTNAME=$(hostname -f 2>/dev/null || hostname)
print_success "Server IP: $SERVER_IP"
print_success "Server hostname: $SERVER_HOSTNAME"

# Create application directory
print_info "Creating application directory: $APP_DIR"
mkdir -p "$APP_DIR"
mkdir -p "$APP_DIR/data/uploads"
mkdir -p "$APP_DIR/logs"
print_success "Directories created"

# Pull Docker image
print_info "Pulling Docker image: $DOCKER_IMAGE"
if docker pull "$DOCKER_IMAGE"; then
    print_success "Image pulled successfully"
else
    print_error "Failed to pull image from Docker Hub"
    echo ""
    echo "Make sure the image is published to Docker Hub:"
    echo "  1. Build: docker build -f Dockerfile.web -t $DOCKER_IMAGE --target production ."
    echo "  2. Login: docker login"
    echo "  3. Push:  docker push $DOCKER_IMAGE"
    exit 1
fi

# Create docker-compose.yml
print_info "Creating docker-compose.yml..."
cat > "$APP_DIR/docker-compose.yml" << 'EOF'
version: '3.8'

services:
  talk-to-doc:
    image: rlyehdoom/talk-to-doc-web:latest
    container_name: talk-to-doc
    restart: unless-stopped
    environment:
      # Whisper Configuration
      - WHISPER_MODEL_SIZE=${WHISPER_MODEL_SIZE:-base}
      - WHISPER_DEVICE=${WHISPER_DEVICE:-cpu}
      - WHISPER_LANGUAGE=${WHISPER_LANGUAGE:-es}
      - ENABLE_GPU=${ENABLE_GPU:-false}

      # API Configuration
      - API_HOST=0.0.0.0
      - API_PORT=8082
      - API_ENABLE_DOCS=${API_ENABLE_DOCS:-true}

      # File Upload
      - API_UPLOAD_DIR=/app/data/uploads
      - API_MAX_UPLOAD_SIZE_MB=${MAX_UPLOAD_SIZE_MB:-100}

      # CORS - Updated automatically
      - API_CORS_ORIGINS=${CORS_ORIGINS:-http://localhost:8082}

      # Logging
      - LOG_LEVEL=${LOG_LEVEL:-INFO}
      - LOG_FORMAT=json
    ports:
      - "127.0.0.1:${HOST_PORT:-8082}:8082"
    volumes:
      # Persistent data
      - ./data:/app/data
      - ./logs:/app/logs
      # Whisper model cache
      - whisper-cache:/app/cache
    healthcheck:
      test: ["CMD", "python", "-c", "import urllib.request; urllib.request.urlopen('http://localhost:8082/api/health').read()"]
      interval: 30s
      timeout: 10s
      retries: 3
      start_period: 40s

volumes:
  whisper-cache:
    name: talk-to-doc-whisper-cache
EOF
print_success "docker-compose.yml created"

# Create .env file with server-specific CORS
print_info "Creating .env configuration file..."
cat > "$APP_DIR/.env" << EOF
# Talk to Doc - Production Configuration
# Edit this file to customize your installation

# Whisper AI Configuration
# Model size: tiny, base, small, medium, large
# Larger models = better accuracy but slower processing
WHISPER_MODEL_SIZE=base
WHISPER_DEVICE=cpu
WHISPER_LANGUAGE=es
ENABLE_GPU=false

# Server Configuration
HOST_PORT=8082
MAX_UPLOAD_SIZE_MB=100

# CORS Origins (comma-separated)
# Configured for Nginx proxy at /talk-to-doc
CORS_ORIGINS=http://localhost,http://127.0.0.1,http://${SERVER_IP},http://${SERVER_HOSTNAME}

# API Documentation
API_ENABLE_DOCS=true

# Logging
LOG_LEVEL=INFO
EOF
print_success ".env file created with server-specific CORS"

# Set permissions
print_info "Setting permissions..."
chmod 755 "$APP_DIR"
chmod -R 755 "$APP_DIR/data"
chmod -R 755 "$APP_DIR/logs"
chmod 600 "$APP_DIR/.env"
print_success "Permissions set"

# Start the service
echo ""
print_info "Starting Talk to Doc service..."
cd "$APP_DIR"
if docker compose up -d; then
    print_success "Service started successfully!"
else
    print_error "Failed to start service"
    exit 1
fi

# Wait for healthcheck
echo ""
print_info "Waiting for service to be healthy..."
sleep 5
for i in {1..30}; do
    if docker inspect talk-to-doc --format='{{.State.Health.Status}}' 2>/dev/null | grep -q "healthy"; then
        print_success "Service is healthy!"
        break
    fi
    echo -n "."
    sleep 2
done
echo ""

# Configure Nginx
echo ""
print_info "Configuring Nginx reverse proxy..."

# Create Nginx configuration
cat > "$NGINX_CONFIG_FILE" << 'NGINX_EOF'
# Talk to Doc - Nginx Configuration
# Serves the application at /talk-to-doc

server {
    listen 80;
    server_name _;

    # Maximum upload size (adjust as needed)
    client_max_body_size 100M;

    # Talk to Doc application at /talk-to-doc
    location /talk-to-doc {
        # Remove /talk-to-doc prefix when proxying
        rewrite ^/talk-to-doc(/.*)$ $1 break;
        rewrite ^/talk-to-doc$ / break;

        # Proxy to Docker container
        proxy_pass http://127.0.0.1:8082;

        # Proxy headers
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection 'upgrade';
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_set_header X-Forwarded-Prefix /talk-to-doc;
        proxy_cache_bypass $http_upgrade;

        # Increase timeouts for long-running transcriptions
        proxy_connect_timeout 600s;
        proxy_send_timeout 600s;
        proxy_read_timeout 600s;
        send_timeout 600s;

        # Buffer settings
        proxy_buffering off;
        proxy_request_buffering off;
    }

    # Health check endpoint (optional, for monitoring)
    location /talk-to-doc-health {
        proxy_pass http://127.0.0.1:8082/api/health;
        proxy_set_header Host $host;
        access_log off;
    }
}
NGINX_EOF

print_success "Nginx configuration created: $NGINX_CONFIG_FILE"

# Enable the site
print_info "Enabling Nginx site..."
if [ -d "/etc/nginx/sites-enabled" ]; then
    # Debian/Ubuntu style
    ln -sf "$NGINX_CONFIG_FILE" "$NGINX_ENABLED_FILE" 2>/dev/null || true
    print_success "Site enabled in sites-enabled"
else
    # CentOS/RHEL style - include in main config if not already included
    if ! grep -q "include.*talk-to-doc" /etc/nginx/nginx.conf 2>/dev/null; then
        # Add include directive in http block
        sed -i '/http {/a \    include /etc/nginx/sites-available/talk-to-doc;' /etc/nginx/nginx.conf 2>/dev/null || true
    fi
    print_success "Configuration included in nginx.conf"
fi

# Test Nginx configuration
print_info "Testing Nginx configuration..."
if nginx -t 2>&1 | grep -q "successful"; then
    print_success "Nginx configuration is valid"
else
    print_error "Nginx configuration test failed!"
    nginx -t
    print_warning "Continuing anyway... You may need to fix the configuration manually"
fi

# Reload Nginx
print_info "Reloading Nginx..."
if systemctl reload nginx; then
    print_success "Nginx reloaded successfully"
else
    print_warning "Failed to reload Nginx. Trying restart..."
    systemctl restart nginx
fi

# Configure firewall if available
echo ""
print_info "Checking firewall configuration..."
if command -v ufw &> /dev/null && ufw status | grep -q "Status: active"; then
    print_info "Configuring UFW firewall..."
    ufw allow 80/tcp comment "Talk to Doc - HTTP" 2>/dev/null || true
    ufw allow 443/tcp comment "Talk to Doc - HTTPS" 2>/dev/null || true
    print_success "UFW rules added"
elif command -v firewall-cmd &> /dev/null && systemctl is-active --quiet firewalld; then
    print_info "Configuring firewalld..."
    firewall-cmd --permanent --add-service=http 2>/dev/null || true
    firewall-cmd --permanent --add-service=https 2>/dev/null || true
    firewall-cmd --reload 2>/dev/null || true
    print_success "Firewalld rules added"
else
    print_warning "No active firewall detected. Make sure port 80 is accessible."
fi

# Display installation summary
echo ""
echo -e "${GREEN}========================================"
echo "  Installation Complete!"
echo "========================================${NC}"
echo ""
echo "📁 Installation directory: $APP_DIR"
echo "🐳 Docker image: $DOCKER_IMAGE"
echo "🌐 Server IP: $SERVER_IP"
echo "🖥️  Server hostname: $SERVER_HOSTNAME"
echo ""
echo -e "${GREEN}🎉 Access Talk to Doc at:${NC}"
echo ""
echo "   📍 Local:      http://localhost/talk-to-doc"
echo "   📍 IP:         http://${SERVER_IP}/talk-to-doc"
echo "   📍 Hostname:   http://${SERVER_HOSTNAME}/talk-to-doc"
echo ""
echo -e "${BLUE}📚 API Documentation:${NC}"
echo "   http://${SERVER_IP}/talk-to-doc/docs"
echo ""
echo -e "${BLUE}🔧 Management Commands:${NC}"
echo ""
echo "  View logs:"
echo "    docker compose -f $APP_DIR/docker-compose.yml logs -f"
echo ""
echo "  Stop service:"
echo "    docker compose -f $APP_DIR/docker-compose.yml down"
echo ""
echo "  Restart service:"
echo "    docker compose -f $APP_DIR/docker-compose.yml restart"
echo ""
echo "  Update to latest version:"
echo "    docker compose -f $APP_DIR/docker-compose.yml pull"
echo "    docker compose -f $APP_DIR/docker-compose.yml up -d"
echo ""
echo "  Reload Nginx:"
echo "    systemctl reload nginx"
echo ""
echo -e "${BLUE}📝 Configuration Files:${NC}"
echo "  Application: $APP_DIR/.env"
echo "  Nginx:       $NGINX_CONFIG_FILE"
echo "  Data:        $APP_DIR/data"
echo "  Logs:        $APP_DIR/logs"
echo ""
echo -e "${YELLOW}⚠️  Important Notes:${NC}"
echo ""
echo "  1. The application is accessible at /talk-to-doc (not root)"
echo "  2. First transcription will download the Whisper model (~500MB)"
echo "  3. For HTTPS, configure SSL certificate in Nginx"
echo "  4. To change the URL path, edit $NGINX_CONFIG_FILE"
echo "  5. CORS has been configured for this server automatically"
echo ""
echo -e "${BLUE}🔐 Next Steps for Production:${NC}"
echo ""
echo "  1. Configure HTTPS with Let's Encrypt:"
echo "     apt-get install certbot python3-certbot-nginx  # Ubuntu/Debian"
echo "     certbot --nginx -d $SERVER_HOSTNAME"
echo ""
echo "  2. Adjust Whisper model for better accuracy:"
echo "     Edit $APP_DIR/.env and set WHISPER_MODEL_SIZE=medium"
echo "     docker compose -f $APP_DIR/docker-compose.yml restart"
echo ""
echo "  3. Setup regular backups:"
echo "     tar -czf talk-to-doc-backup.tar.gz $APP_DIR/data"
echo ""
print_success "Talk to Doc is ready to use!"
echo ""
