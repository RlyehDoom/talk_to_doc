#!/bin/bash
# Script to build and publish Talk to Doc Web App to Docker Hub
# Usage: bash docker-publish-web.sh [version-tag]
#   Example: bash docker-publish-web.sh v1.0.0
#   Example: bash docker-publish-web.sh latest
#   Example: bash docker-publish-web.sh  (prompts for tag)

set -e

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

# Configuration
DOCKER_USERNAME="${DOCKER_USERNAME:-rlyehdoom}"
IMAGE_NAME="talk-to-doc-web"
FULL_IMAGE="$DOCKER_USERNAME/$IMAGE_NAME"

echo -e "${BLUE}"
echo "========================================"
echo "  Talk to Doc Web - Docker Hub Publisher"
echo "========================================"
echo -e "${NC}"
echo ""

# Get version tag from command line or prompt
if [ -n "$1" ]; then
    VERSION_TAG="$1"
    echo -e "${GREEN}Using version tag from argument: $VERSION_TAG${NC}"
else
    echo -e "${YELLOW}Enter version tag (or press Enter for 'latest'):${NC}"
    read -r VERSION_TAG
    VERSION_TAG="${VERSION_TAG:-latest}"
fi

echo ""
echo -e "${BLUE}Configuration:${NC}"
echo "  Docker Hub user: $DOCKER_USERNAME"
echo "  Image name:      $IMAGE_NAME"
echo "  Full image:      $FULL_IMAGE:$VERSION_TAG"
echo ""

# Ask if also want to tag as latest (only if not already latest)
TAG_LATEST=false
if [ "$VERSION_TAG" != "latest" ]; then
    echo -e "${YELLOW}Also tag and push as 'latest'? (y/N):${NC}"
    read -p "> " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        TAG_LATEST=true
        echo -e "${GREEN}✓ Will also tag as: $FULL_IMAGE:latest${NC}"
    else
        echo -e "${BLUE}ℹ  Will only tag as: $FULL_IMAGE:$VERSION_TAG${NC}"
    fi
    echo ""
fi

# Confirm
read -p "Continue? (y/N): " -n 1 -r
echo
if [[ ! $REPLY =~ ^[Yy]$ ]]; then
    echo "Cancelled"
    exit 1
fi

# Check if Docker is running
echo -e "${BLUE}[1/6] Checking Docker...${NC}"
if ! docker info > /dev/null 2>&1; then
    echo -e "${RED}ERROR: Docker is not running!${NC}"
    exit 1
fi
echo -e "${GREEN}✓ Docker is running${NC}"
echo ""

# Build the image
echo -e "${BLUE}[2/6] Building production image...${NC}"
echo "Building with tag: $FULL_IMAGE:$VERSION_TAG"
echo "This may take several minutes..."
if docker build -f Dockerfile.web -t "$FULL_IMAGE:$VERSION_TAG" --target production .; then
    echo -e "${GREEN}✓ Build successful${NC}"

    # Show image size
    IMAGE_SIZE=$(docker images "$FULL_IMAGE:$VERSION_TAG" --format "{{.Size}}")
    echo -e "${GREEN}✓ Image size: $IMAGE_SIZE${NC}"
else
    echo -e "${RED}ERROR: Build failed!${NC}"
    exit 1
fi
echo ""

# Tag as latest if requested
if [ "$TAG_LATEST" = "true" ]; then
    echo -e "${BLUE}[3/6] Tagging as latest...${NC}"
    docker tag "$FULL_IMAGE:$VERSION_TAG" "$FULL_IMAGE:latest"
    echo -e "${GREEN}✓ Tagged as latest${NC}"
    echo ""
else
    echo -e "${BLUE}[3/6] Skipping 'latest' tag${NC}"
    echo ""
fi

# Login to Docker Hub
echo -e "${BLUE}[4/6] Logging in to Docker Hub...${NC}"
echo "Please enter your Docker Hub credentials:"
if docker login; then
    echo -e "${GREEN}✓ Login successful${NC}"
else
    echo -e "${RED}ERROR: Login failed!${NC}"
    exit 1
fi
echo ""

# Push version tag
echo -e "${BLUE}[5/6] Pushing $FULL_IMAGE:$VERSION_TAG...${NC}"
if docker push "$FULL_IMAGE:$VERSION_TAG"; then
    echo -e "${GREEN}✓ Push successful${NC}"
else
    echo -e "${RED}ERROR: Push failed!${NC}"
    exit 1
fi
echo ""

# Push latest tag if requested
if [ "$TAG_LATEST" = "true" ]; then
    echo -e "${BLUE}[6/6] Pushing $FULL_IMAGE:latest...${NC}"
    if docker push "$FULL_IMAGE:latest"; then
        echo -e "${GREEN}✓ Push successful${NC}"
    else
        echo -e "${RED}ERROR: Push failed!${NC}"
        exit 1
    fi
    echo ""
else
    echo -e "${BLUE}[6/6] Skipping 'latest' push${NC}"
    echo ""
fi

# Summary
echo ""
echo -e "${GREEN}========================================"
echo "  Publish Complete!"
echo "========================================${NC}"
echo ""
echo "📦 Published images:"
echo "   $FULL_IMAGE:$VERSION_TAG"
if [ "$TAG_LATEST" = "true" ]; then
    echo "   $FULL_IMAGE:latest"
fi
echo ""
echo "🌐 Docker Hub URL:"
echo "   https://hub.docker.com/r/$DOCKER_USERNAME/$IMAGE_NAME"
echo ""
echo -e "${BLUE}Update production server:${NC}"
echo "  bash docker-update-production.sh $VERSION_TAG"
if [ "$TAG_LATEST" = "true" ]; then
    echo "  # or use latest:"
    echo "  bash docker-update-production.sh latest"
fi
echo ""
echo -e "${BLUE}Or manually:${NC}"
echo "  docker pull $FULL_IMAGE:$VERSION_TAG"
if [ "$TAG_LATEST" = "true" ]; then
    echo "  docker pull $FULL_IMAGE:latest"
fi
echo ""
