#!/usr/bin/env python3
"""
Simple startup script for the CallLogs Uploader API server
"""
import os
import sys
import subprocess
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def check_environment():
    """Check if environment is properly set up"""
    
    # Check if .env file exists
    if not os.path.exists('.env'):
        logger.warning("No .env file found. Copy .env.example to .env and configure credentials.")
        return False
    
    # Check if playwright browsers are installed
    try:
        result = subprocess.run(['playwright', 'install', '--dry-run'], 
                              capture_output=True, text=True)
        if 'chromium' not in result.stdout.lower():
            logger.warning("Playwright browsers may not be installed. Run: playwright install chromium")
            return False
    except FileNotFoundError:
        logger.error("Playwright not found. Install with: pip install playwright")
        return False
    
    logger.info("Environment check passed!")
    return True

def start_server():
    """Start the FastAPI server"""
    port = os.getenv('PORT', '8000')
    host = os.getenv('HOST', '0.0.0.0')
    
    logger.info(f"Starting CallLogs Uploader API on {host}:{port}")
    logger.info("Available endpoints:")
    logger.info(f"  http://{host}:{port}/healthz     - Health check")
    logger.info(f"  http://{host}:{port}/run         - Run export (synchronous)")
    logger.info(f"  http://{host}:{port}/run-async   - Run export (background)")
    logger.info(f"  http://{host}:{port}/docs        - API documentation")
    
    # Start uvicorn server
    os.system(f'uvicorn app:app --host {host} --port {port} --reload')

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == '--skip-check':
        logger.info("Skipping environment check...")
        start_server()
    else:
        if check_environment():
            start_server()
        else:
            logger.error("Environment check failed. Fix the issues above or use --skip-check to start anyway.")
            sys.exit(1)