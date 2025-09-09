import asyncio
import logging
from typing import Dict, Any, List
from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.responses import JSONResponse
from pydantic import BaseModel
import uvicorn
from datetime import datetime
import os
from automation import run_export

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

app = FastAPI(
    title="CallLogs Uploader API",
    description="API for automated call logs download from PressOne",
    version="1.0.0"
)

# Response models
class HealthResponse(BaseModel):
    ok: bool
    timestamp: str
    service: str

class ExportResponse(BaseModel):
    status: str
    artifacts: List[str]
    timestamp: str
    message: str

class ExportError(BaseModel):
    status: str
    error: str
    timestamp: str

# Global state for tracking running jobs
running_jobs = {}

@app.get("/healthz", response_model=HealthResponse)
async def health():
    """Health check endpoint"""
    return HealthResponse(
        ok=True,
        timestamp=datetime.now().isoformat(),
        service="CallLogs Uploader"
    )

@app.post("/run", response_model=ExportResponse)
async def run_export_endpoint():
    """
    Run the call logs export automation
    Returns the status and any artifacts created
    """
    try:
        logger.info("Starting call logs export automation...")
        
        # Run the automation (this is synchronous and keeps request open)
        artifacts = await run_export()
        
        logger.info("Call logs export completed successfully")
        return ExportResponse(
            status="success",
            artifacts=artifacts,
            timestamp=datetime.now().isoformat(),
            message="Call logs export completed successfully"
        )
        
    except Exception as e:
        logger.error(f"Export automation failed: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail={
                "status": "error",
                "error": str(e),
                "timestamp": datetime.now().isoformat()
            }
        )

@app.post("/run-async")
async def run_export_async(background_tasks: BackgroundTasks):
    """
    Run the call logs export automation in the background
    Returns immediately with a job ID for status tracking
    """
    job_id = f"job_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
    
    try:
        # Add background task
        background_tasks.add_task(run_background_export, job_id)
        
        # Store job status
        running_jobs[job_id] = {
            "status": "running",
            "started_at": datetime.now().isoformat(),
            "artifacts": []
        }
        
        logger.info(f"Started background export job: {job_id}")
        
        return JSONResponse(
            status_code=202,
            content={
                "status": "accepted",
                "job_id": job_id,
                "message": "Export job started in background",
                "check_status_url": f"/status/{job_id}"
            }
        )
        
    except Exception as e:
        logger.error(f"Failed to start background export: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/status/{job_id}")
async def get_job_status(job_id: str):
    """Get the status of a background export job"""
    if job_id not in running_jobs:
        raise HTTPException(status_code=404, detail="Job not found")
    
    return running_jobs[job_id]

@app.get("/jobs")
async def list_jobs():
    """List all jobs and their statuses"""
    return {"jobs": running_jobs}

async def run_background_export(job_id: str):
    """
    Background task to run the export automation
    Updates the job status in running_jobs
    """
    try:
        logger.info(f"Background export job {job_id} starting...")
        
        # Update job status
        running_jobs[job_id]["status"] = "running"
        
        # Run the actual automation
        artifacts = await run_export()
        
        # Update job with success
        running_jobs[job_id].update({
            "status": "completed",
            "completed_at": datetime.now().isoformat(),
            "artifacts": artifacts,
            "message": "Export completed successfully"
        })
        
        logger.info(f"Background export job {job_id} completed successfully")
        
    except Exception as e:
        # Update job with error
        running_jobs[job_id].update({
            "status": "failed",
            "failed_at": datetime.now().isoformat(),
            "error": str(e),
            "message": f"Export failed: {str(e)}"
        })
        
        logger.error(f"Background export job {job_id} failed: {str(e)}")

@app.on_event("startup")
async def startup_event():
    """Initialize the application"""
    logger.info("CallLogs Uploader API starting up...")
    logger.info("Available endpoints:")
    logger.info("  GET  /healthz     - Health check")
    logger.info("  POST /run         - Run export (synchronous)")
    logger.info("  POST /run-async   - Run export (background)")
    logger.info("  GET  /status/{id} - Check job status")
    logger.info("  GET  /jobs        - List all jobs")

@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup on shutdown"""
    logger.info("CallLogs Uploader API shutting down...")

if __name__ == "__main__":
    # Run the FastAPI server
    port = int(os.getenv("PORT", 8080))  # Cloud Run uses 8080 by default
    host = os.getenv("HOST", "0.0.0.0")
    environment = os.getenv("ENVIRONMENT", "development")
    
    logger.info(f"Starting server on {host}:{port}")
    logger.info(f"Environment: {environment}")
    
    # Disable reload in production (Cloud Run)
    reload_enabled = environment != "production"
    
    uvicorn.run(
        "app:app",
        host=host,
        port=port,
        reload=reload_enabled,
        log_level="info",
        workers=1  # Single worker for Cloud Run
    )