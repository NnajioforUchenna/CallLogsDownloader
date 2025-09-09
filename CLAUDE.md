# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

CallLogs Uploader is a FastAPI-based web automation service that downloads call logs from PressOne (https://pressone.africa) using Playwright browser automation. The service provides both synchronous and asynchronous REST endpoints and is containerized for deployment on Google Cloud Run.

## Architecture

**Core Components:**
- **FastAPI Application** (`app.py`) - REST API server with health checks, sync/async endpoints, and job tracking
- **Automation Service** (`automation.py`) - Service layer wrapper that manages the automation lifecycle
- **Browser Automation** (`download_call_logs_automation.py`) - Playwright-based PressOne interaction and CSV export
- **Cloud Deployment** - Docker containerization with Google Cloud Run configuration

**Key Design Patterns:**
- Service wrapper pattern separating API concerns from automation logic
- Background task processing with job status tracking
- Retry logic for network operations and login attempts
- Environment-based configuration (development vs production)

## Development Commands

```bash
# Local development setup
python -m venv .venv
source .venv/bin/activate  # macOS/Linux
# OR
.venv\Scripts\activate     # Windows

pip install -r requirements.txt

# Install Playwright browsers
playwright install chromium

# Environment configuration
cp .env.example .env
# Edit .env with PressOne credentials

# Run the FastAPI server (development)
python app.py
# OR
uvicorn app:app --reload --host 0.0.0.0 --port 8080

# Test the automation directly
python download_call_logs_automation.py

# Run API tests
python test_api.py
python test_simple.py
```

## API Endpoints

```bash
# Health check
curl localhost:8080/healthz

# Run automation (synchronous - waits for completion)
curl -X POST localhost:8080/run

# Run automation (asynchronous - returns job ID)
curl -X POST localhost:8080/run-async

# Check job status
curl localhost:8080/status/{job_id}

# List all jobs
curl localhost:8080/jobs

# API documentation (Swagger UI)
open http://localhost:8080/docs
```

## Deployment

**Google Cloud Run Deployment:**
```bash
# Quick deployment (ensure gcloud CLI is configured)
./build_and_deploy.sh your-gcp-project-id us-central1

# Manual steps
docker build -t gcr.io/PROJECT_ID/calllogs-uploader .
docker push gcr.io/PROJECT_ID/calllogs-uploader
gcloud run deploy calllogs-uploader --image=gcr.io/PROJECT_ID/calllogs-uploader
```

**Environment Variables (Production):**
- `PRESSONE_EMAIL` - PressOne login email
- `PRESSONE_PASSWORD` - PressOne login password  
- `ENVIRONMENT=production` - Enables headless mode and production optimizations
- `PORT=8080` - Server port (Cloud Run default)
- `DOWNLOAD_DIR=/app/downloads` - File download directory

## Browser Automation Details

**Playwright Configuration:**
- Uses Chromium browser with configurable headless mode
- Development: `headless=False` with `slow_mo=1000` for debugging
- Production: `headless=True` for Cloud Run deployment
- Implements retry logic for login attempts (max 3 attempts)
- 5-minute default timeout for operations

**PressOne Integration Flow:**
1. Navigate to https://pressone.africa and click login
2. Fill credentials and attempt login with retry logic  
3. Navigate to call records page (/managers/call-records)
4. Click "Export CSV" and select "Last 7 days"
5. Confirm export (files may be sent via email or downloaded)

## Testing

```bash
# Run basic automation test
python test_simple.py

# Test API endpoints
python test_api.py

# Setup verification
python test_setup.py
```

## Docker Configuration

**Multi-stage Dockerfile highlights:**
- Python 3.12 slim base image
- Installs Playwright browser dependencies for Cloud Run
- Creates non-root `appuser` for security
- Installs Chromium browser in user context
- Health check endpoint at `/healthz`
- Single worker configuration for Cloud Run

## Important Implementation Notes

**Error Handling:**
- Custom `AutomationError` exception class in automation.py:16
- Login retry logic with network timeout handling in download_call_logs_automation.py:96
- Background task error tracking in running_jobs dictionary

**File Management:**
- Downloads tracked by comparing before/after file listings in automation.py:45-54
- Automatic cleanup of files older than 24 hours via automation.py:89
- Support for CSV, XLSX, XLS file detection

**Cloud Run Optimizations:**
- Single concurrency (containerConcurrency: 1) to avoid browser conflicts
- 900-second timeout for long automation runs  
- 2Gi memory and 2 CPU allocation for browser operations
- Scales to zero when not in use for cost efficiency

## Google Cloud Scheduler Configuration

The CallLogs Uploader includes automated scheduling via Google Cloud Scheduler for regular call log exports during business hours.

### Scheduler Job Details

- **Job Name:** `calllogs-hourly-export`
- **Location:** `us-central1`
- **Schedule:** `0 8-20 * * *` (Every hour from 8am to 8pm)
- **Time Zone:** `America/New_York`
- **Status:** ✅ ENABLED

### Schedule Configuration

**Cron Expression:** `0 8-20 * * *`
- `0` = At minute 0 (top of the hour)
- `8-20` = Hours 8am through 8pm (20:00 in 24-hour format)
- `* * *` = Every day, every month, every day of week
- **Time Zone:** Eastern Time (America/New_York)
- **Frequency:** 13 executions per day (8am, 9am, 10am, ..., 8pm)

### Job Configuration

- **Target URL:** `https://calllogs-uploader-352247966892.us-central1.run.app/run`
- **HTTP Method:** POST
- **Headers:** `Content-Type: application/json`
- **Timeout:** 180 seconds (3 minutes)
- **Retry Config:** Up to 5 retries with exponential backoff (5s to 3600s)

### Scheduler Management Commands

```bash
# List all scheduled jobs
gcloud scheduler jobs list --location=us-central1

# View job details
gcloud scheduler jobs describe calllogs-hourly-export --location=us-central1

# Manually trigger the job (for testing)
gcloud scheduler jobs run calllogs-hourly-export --location=us-central1

# Pause the job
gcloud scheduler jobs pause calllogs-hourly-export --location=us-central1

# Resume the job
gcloud scheduler jobs resume calllogs-hourly-export --location=us-central1

# Update schedule (example: change to every 30 minutes)
gcloud scheduler jobs update http calllogs-hourly-export \
    --location=us-central1 \
    --schedule="0,30 8-20 * * *"

# Delete the job (if needed)
gcloud scheduler jobs delete calllogs-hourly-export --location=us-central1
```

### Monitoring and Troubleshooting

**Monitoring Sources:**
- **Cloud Scheduler Console:** Monitor job execution status and history
- **Cloud Run Logs:** Check automation results and errors
- **Cloud Logging:** Centralized log aggregation across services

**Common Monitoring Commands:**
```bash
# Check scheduler job execution history
gcloud logging read "resource.type=cloud_scheduler_job AND resource.labels.job_id=calllogs-hourly-export" --limit=10

# Monitor Cloud Run service logs
gcloud beta run services logs read calllogs-uploader --region=us-central1 --limit=20

# Check for failed scheduler executions
gcloud logging read "resource.type=cloud_scheduler_job AND severity=ERROR" --limit=10
```

### Automation Process

The scheduled automation performs the following steps every hour:
1. **Authentication:** Login to PressOne using stored credentials
2. **Navigation:** Navigate to call records management page
3. **Export Configuration:** Select "Last 7 days" export option
4. **CSV Generation:** Trigger CSV export (files sent via email or downloaded)
5. **Cleanup:** Close browser session and cleanup temporary files
6. **Scaling:** Cloud Run scales down to zero when not in use

### Cost Optimization

- **Scheduled Execution:** Only runs during business hours (8am-8pm ET)
- **Auto-scaling:** Cloud Run scales to zero between executions
- **Resource Efficiency:** Optimized memory and CPU allocation
- **Retry Logic:** Prevents unnecessary duplicate runs on transient failures

### Security Considerations

- **Environment Variables:** PressOne credentials stored as Cloud Run environment variables
- **IAM Permissions:** Scheduler service account has minimal required permissions
- **Network Security:** HTTPS-only communication between services
- **Secret Management:** Consider using Google Secret Manager for sensitive data