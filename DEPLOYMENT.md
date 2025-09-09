# CallLogs Uploader - Google Cloud Run Deployment Guide

This guide covers deploying the CallLogs Uploader automation to Google Cloud Run.

## Prerequisites

### Local Development Setup
1. **Docker** - For building container images
2. **Google Cloud CLI** - For deployment
3. **GCP Project** - With billing enabled

### GCP Services Required
- **Cloud Run** - For container hosting
- **Container Registry** - For storing Docker images
- **Secret Manager** (optional) - For secure credential storage

## Quick Deployment

### 1. Setup
```bash
# Clone and navigate to the project
cd backend/CallLogsDownloader

# Install gcloud CLI if not already installed
# https://cloud.google.com/sdk/docs/install

# Authenticate with Google Cloud
gcloud auth login
gcloud auth configure-docker
```

### 2. Configure Project
```bash
# Set your GCP project ID
export PROJECT_ID="your-gcp-project-id"
gcloud config set project $PROJECT_ID

# Enable required APIs
gcloud services enable run.googleapis.com
gcloud services enable containerregistry.googleapis.com
```

### 3. Deploy
```bash
# Make deployment script executable
chmod +x build_and_deploy.sh

# Deploy to Cloud Run
./build_and_deploy.sh $PROJECT_ID us-central1
```

## Manual Deployment Steps

### 1. Build Docker Image
```bash
# Build the container image
docker build -t gcr.io/$PROJECT_ID/calllogs-uploader .

# Push to Google Container Registry
docker push gcr.io/$PROJECT_ID/calllogs-uploader
```

### 2. Deploy to Cloud Run
```bash
gcloud run deploy calllogs-uploader \
    --image=gcr.io/$PROJECT_ID/calllogs-uploader \
    --region=us-central1 \
    --platform=managed \
    --allow-unauthenticated \
    --memory=2Gi \
    --cpu=2 \
    --timeout=900 \
    --concurrency=1 \
    --max-instances=10 \
    --port=8080
```

## Environment Configuration

### Required Environment Variables
```bash
# Set environment variables during deployment
gcloud run services update calllogs-uploader \
    --region=us-central1 \
    --set-env-vars="PRESSONE_EMAIL=your-email@example.com,PRESSONE_PASSWORD=your-password"
```

### Using Google Secret Manager (Recommended)
```bash
# Create secrets
echo "your-email@example.com" | gcloud secrets create pressone-email --data-file=-
echo "your-password" | gcloud secrets create pressone-password --data-file=-

# Deploy with secrets
gcloud run deploy calllogs-uploader \
    --image=gcr.io/$PROJECT_ID/calllogs-uploader \
    --region=us-central1 \
    --set-secrets="PRESSONE_EMAIL=pressone-email:latest,PRESSONE_PASSWORD=pressone-password:latest"
```

## Configuration Options

### Resource Allocation
- **Memory**: 2Gi (can be adjusted based on usage)
- **CPU**: 2 (recommended for browser automation)
- **Timeout**: 900s (15 minutes for long-running automation)
- **Concurrency**: 1 (one automation per instance)

### Scaling Configuration
- **Min instances**: 0 (cost-effective scaling to zero)
- **Max instances**: 10 (adjust based on expected load)

## Security Considerations

### 1. Authentication
```bash
# For authenticated access only
gcloud run services remove-iam-policy-binding calllogs-uploader \
    --region=us-central1 \
    --member="allUsers" \
    --role="roles/run.invoker"

# Add specific users/service accounts
gcloud run services add-iam-policy-binding calllogs-uploader \
    --region=us-central1 \
    --member="user:your-email@domain.com" \
    --role="roles/run.invoker"
```

### 2. VPC Configuration (Optional)
```bash
# Deploy to VPC connector for private network access
gcloud run deploy calllogs-uploader \
    --vpc-connector=your-vpc-connector \
    --vpc-egress=private-ranges-only
```

## Monitoring and Logging

### View Logs
```bash
# Real-time logs
gcloud run services logs tail calllogs-uploader --region=us-central1

# Historical logs
gcloud run services logs read calllogs-uploader --region=us-central1 --limit=100
```

### Health Monitoring
The service includes built-in health checks at `/healthz` endpoint.

### Metrics
Monitor through Google Cloud Console:
- **Cloud Run** > **calllogs-uploader** > **Metrics**
- Key metrics: Request count, Response time, Error rate, Memory usage

## API Usage

Once deployed, the service provides these endpoints:

```bash
# Get service URL
SERVICE_URL=$(gcloud run services describe calllogs-uploader --region=us-central1 --format='value(status.url)')

# Health check
curl $SERVICE_URL/healthz

# Run automation (synchronous)
curl -X POST $SERVICE_URL/run

# Run automation (background)
curl -X POST $SERVICE_URL/run-async

# Check job status
curl $SERVICE_URL/status/job_id

# API documentation
open $SERVICE_URL/docs
```

## Troubleshooting

### Common Issues

#### 1. Container Build Failures
```bash
# Check Docker daemon is running
docker info

# Verify Dockerfile syntax
docker build --no-cache -t test-build .
```

#### 2. Playwright Browser Issues
```bash
# The Dockerfile includes all necessary browser dependencies
# If issues persist, check the container logs for missing dependencies
```

#### 3. Timeout Issues
```bash
# Increase timeout if automation takes longer
gcloud run services update calllogs-uploader \
    --region=us-central1 \
    --timeout=1200  # 20 minutes
```

#### 4. Memory Issues
```bash
# Increase memory allocation
gcloud run services update calllogs-uploader \
    --region=us-central1 \
    --memory=4Gi
```

### Debug Container Locally
```bash
# Run container locally for testing
docker run -p 8080:8080 \
    -e PRESSONE_EMAIL=your-email \
    -e PRESSONE_PASSWORD=your-password \
    gcr.io/$PROJECT_ID/calllogs-uploader
```

## Cost Optimization

### 1. Scaling to Zero
The service scales to zero when not in use, minimizing costs.

### 2. Resource Right-sizing
Monitor actual usage and adjust CPU/memory allocation:
```bash
# Reduce resources if not needed
gcloud run services update calllogs-uploader \
    --region=us-central1 \
    --memory=1Gi \
    --cpu=1
```

### 3. Regional Deployment
Deploy in the region closest to your users to reduce latency and costs.

## Maintenance

### Update Deployment
```bash
# Rebuild and redeploy
./build_and_deploy.sh $PROJECT_ID us-central1

# Or update with new image tag
gcloud run services update calllogs-uploader \
    --region=us-central1 \
    --image=gcr.io/$PROJECT_ID/calllogs-uploader:new-tag
```

### Cleanup
```bash
# Delete the service
gcloud run services delete calllogs-uploader --region=us-central1

# Clean up container images
gcloud container images delete gcr.io/$PROJECT_ID/calllogs-uploader --force-delete-tags
```

## Support

For issues specific to:
- **Cloud Run**: Check Google Cloud documentation
- **Playwright automation**: Review browser automation logs
- **Application errors**: Check service logs using gcloud commands above