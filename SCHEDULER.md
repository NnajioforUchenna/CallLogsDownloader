# CallLogs Uploader - Google Cloud Scheduler Documentation

## Overview

Automated call logs export system using Google Cloud Scheduler to trigger the CallLogs Uploader service every hour during business hours.

## ✅ Current Configuration

### Scheduler Job Details
- **Job Name:** `calllogs-hourly-export`
- **Location:** `us-central1`
- **Schedule:** `0 8-20 * * *` (Every hour from 8am to 8pm)
- **Time Zone:** `America/New_York`
- **Status:** ✅ **ENABLED**

### 🕐 Schedule Explanation
- **Cron Expression:** `0 8-20 * * *`
  - `0` = At minute 0 (top of the hour)
  - `8-20` = Hours 8am through 8pm (20:00 in 24-hour format)
  - `* * *` = Every day, every month, every day of week
- **Time Zone:** Eastern Time (America/New_York)
- **Frequency:** 13 times per day (8am, 9am, 10am, ..., 8pm)

### 🎯 Job Configuration
- **Target URL:** `https://calllogs-uploader-352247966892.us-central1.run.app/run`
- **HTTP Method:** POST
- **Headers:** `Content-Type: application/json`
- **Timeout:** 180 seconds (3 minutes)
- **Retry Config:** Up to 5 retries with exponential backoff

## 📋 Management Commands

### Basic Operations
```bash
# List all scheduled jobs
gcloud scheduler jobs list --location=us-central1

# View job details
gcloud scheduler jobs describe calllogs-hourly-export --location=us-central1

# Manually trigger the job (for testing)
gcloud scheduler jobs run calllogs-hourly-export --location=us-central1
```

### Job Control
```bash
# Pause the job
gcloud scheduler jobs pause calllogs-hourly-export --location=us-central1

# Resume the job
gcloud scheduler jobs resume calllogs-hourly-export --location=us-central1

# Delete the job (if needed)
gcloud scheduler jobs delete calllogs-hourly-export --location=us-central1
```

### Schedule Modifications
```bash
# Change to every 30 minutes during business hours
gcloud scheduler jobs update http calllogs-hourly-export \
    --location=us-central1 \
    --schedule="0,30 8-20 * * *"

# Change to every 2 hours
gcloud scheduler jobs update http calllogs-hourly-export \
    --location=us-central1 \
    --schedule="0 8-20/2 * * *"

# Change to weekdays only
gcloud scheduler jobs update http calllogs-hourly-export \
    --location=us-central1 \
    --schedule="0 8-20 * * 1-5"

# Change timezone to UTC
gcloud scheduler jobs update http calllogs-hourly-export \
    --location=us-central1 \
    --time-zone="UTC"
```

## 🔍 Monitoring and Troubleshooting

### Monitoring Commands
```bash
# Check scheduler job execution history
gcloud logging read "resource.type=cloud_scheduler_job AND resource.labels.job_id=calllogs-hourly-export" --limit=10

# Monitor Cloud Run service logs
gcloud beta run services logs read calllogs-uploader --region=us-central1 --limit=20

# Check for failed scheduler executions
gcloud logging read "resource.type=cloud_scheduler_job AND severity=ERROR" --limit=10

# View recent successful executions
gcloud logging read "resource.type=cloud_scheduler_job AND resource.labels.job_id=calllogs-hourly-export AND severity=INFO" --limit=5
```

### Console Monitoring
- **Cloud Scheduler Console:** https://console.cloud.google.com/cloudscheduler
- **Cloud Run Console:** https://console.cloud.google.com/run
- **Cloud Logging Console:** https://console.cloud.google.com/logs

## 📊 Automation Process

The scheduled automation performs these steps every hour:

1. **🔐 Authentication:** Login to PressOne using stored credentials
2. **🧭 Navigation:** Navigate to call records management page  
3. **⚙️ Export Configuration:** Select "Last 7 days" export option
4. **📄 CSV Generation:** Trigger CSV export (files sent via email or downloaded)
5. **🧹 Cleanup:** Close browser session and cleanup temporary files
6. **📉 Scaling:** Cloud Run scales down to zero when not in use

## 💰 Cost Optimization Features

- **Business Hours Only:** Scheduled execution limited to 8am-8pm ET
- **Auto-scaling:** Cloud Run scales to zero between executions  
- **Resource Efficiency:** Optimized 2Gi memory and 2 CPU allocation
- **Retry Logic:** Prevents unnecessary duplicate runs on transient failures
- **Regional Deployment:** Uses us-central1 for optimal latency and cost

## 🔒 Security Configuration

- **Environment Variables:** PressOne credentials stored securely in Cloud Run
- **IAM Permissions:** Scheduler service account has minimal required permissions
- **Network Security:** HTTPS-only communication between all services
- **Authentication:** No public access - scheduler uses service account auth

## 🚨 Troubleshooting Guide

### Common Issues

**Job Not Executing:**
```bash
# Check job status
gcloud scheduler jobs describe calllogs-hourly-export --location=us-central1

# Verify job is enabled
gcloud scheduler jobs resume calllogs-hourly-export --location=us-central1
```

**Cloud Run Service Errors:**
```bash
# Check service status
gcloud run services describe calllogs-uploader --region=us-central1

# Review error logs
gcloud beta run services logs read calllogs-uploader --region=us-central1 --limit=50
```

**Authentication Failures:**
```bash
# Verify environment variables are set
gcloud run services describe calllogs-uploader --region=us-central1 --format="get(spec.template.spec.template.spec.containers[0].env)"

# Check PressOne credentials in Cloud Run environment
```

### Success Indicators
- ✅ HTTP 200 response from Cloud Run endpoint
- ✅ "Call logs export completed successfully" in logs
- ✅ Browser automation completes without errors
- ✅ CSV export request submitted to PressOne

## 📅 Schedule Examples

```bash
# Every 15 minutes during business hours
"*/15 8-20 * * *"

# Every hour on weekdays only
"0 8-20 * * 1-5"

# Every 2 hours, 24/7
"0 */2 * * *"

# Daily at 9am
"0 9 * * *"

# Every 30 minutes on weekdays during business hours
"0,30 8-20 * * 1-5"
```

## 🔗 Related Services

- **Cloud Run Service:** `calllogs-uploader` (us-central1)
- **Container Image:** `gcr.io/realtime-sales-analysis/calllogs-uploader:v2`
- **Project:** `realtime-sales-analysis`
- **Other Services:** `sales-mentor-api`, `whatsapp-webhook`

---

**Last Updated:** September 9, 2025  
**Next Scheduled Execution:** Every hour from 8am-8pm ET  
**Status:** ✅ Fully Operational