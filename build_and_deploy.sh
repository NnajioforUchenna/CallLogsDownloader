#!/bin/bash

# Build and Deploy script for Google Cloud Run
# Usage: ./build_and_deploy.sh [PROJECT_ID] [REGION]

set -e

# Configuration
PROJECT_ID=${1:-"your-gcp-project-id"}
REGION=${2:-"us-central1"}
SERVICE_NAME="calllogs-uploader"
IMAGE_NAME="gcr.io/${PROJECT_ID}/${SERVICE_NAME}"

echo "🚀 Building and deploying CallLogs Uploader to Google Cloud Run"
echo "Project: ${PROJECT_ID}"
echo "Region: ${REGION}"
echo "Service: ${SERVICE_NAME}"
echo "=========================================="

# Check if gcloud is installed
if ! command -v gcloud &> /dev/null; then
    echo "❌ gcloud CLI is not installed. Please install it first."
    exit 1
fi

# Check if Docker is running
if ! docker info &> /dev/null; then
    echo "❌ Docker is not running. Please start Docker first."
    exit 1
fi

# Set the project
echo "📋 Setting GCP project..."
gcloud config set project ${PROJECT_ID}

# Configure Docker for GCR
echo "🔐 Configuring Docker for Google Container Registry..."
gcloud auth configure-docker --quiet

# Build the Docker image
echo "🏗️  Building Docker image..."
docker build -t ${IMAGE_NAME}:latest .

# Tag with timestamp for versioning
TIMESTAMP=$(date +"%Y%m%d-%H%M%S")
docker tag ${IMAGE_NAME}:latest ${IMAGE_NAME}:${TIMESTAMP}

# Push to Google Container Registry
echo "📤 Pushing image to Container Registry..."
docker push ${IMAGE_NAME}:latest
docker push ${IMAGE_NAME}:${TIMESTAMP}

# Deploy to Cloud Run
echo "🚀 Deploying to Cloud Run..."
gcloud run deploy ${SERVICE_NAME} \
    --image=${IMAGE_NAME}:latest \
    --region=${REGION} \
    --platform=managed \
    --allow-unauthenticated \
    --memory=2Gi \
    --cpu=2 \
    --timeout=900 \
    --concurrency=1 \
    --max-instances=10 \
    --min-instances=0 \
    --port=8080 \
    --set-env-vars="PORT=8080,ENVIRONMENT=production" \
    --execution-environment=gen2

# Get the service URL
SERVICE_URL=$(gcloud run services describe ${SERVICE_NAME} --region=${REGION} --format='value(status.url)')

echo "✅ Deployment completed successfully!"
echo ""
echo "🌐 Service URL: ${SERVICE_URL}"
echo ""
echo "📋 Quick tests:"
echo "Health check: curl ${SERVICE_URL}/healthz"
echo "API docs:     ${SERVICE_URL}/docs"
echo "Run export:   curl -X POST ${SERVICE_URL}/run"
echo ""
echo "🔧 Management commands:"
echo "View logs:    gcloud run services logs read ${SERVICE_NAME} --region=${REGION}"
echo "Update env:   gcloud run services update ${SERVICE_NAME} --region=${REGION} --set-env-vars=KEY=VALUE"
echo "Delete:       gcloud run services delete ${SERVICE_NAME} --region=${REGION}"

echo ""
echo "⚠️  Remember to:"
echo "1. Set up secret environment variables for PressOne credentials"
echo "2. Configure proper IAM permissions if needed"
echo "3. Monitor resource usage and adjust memory/CPU limits as needed"