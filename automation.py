"""
Automation wrapper module for CallLogs downloader
Provides a clean interface between FastAPI and the Playwright automation
"""
import asyncio
import logging
import os
from typing import List, Dict, Any
from datetime import datetime
from download_call_logs_automation import CallLogsDownloader

logger = logging.getLogger(__name__)

class AutomationError(Exception):
    """Custom exception for automation-related errors"""
    pass

class CallLogsAutomationService:
    """
    Service class that wraps the call logs automation for API use
    """
    
    def __init__(self):
        self.downloader = CallLogsDownloader()
        self.download_dir = os.getenv('DOWNLOAD_DIR', './downloads')
        self.is_cloud_run = os.getenv('ENVIRONMENT') == 'production'
        self.ensure_download_directory()
    
    def ensure_download_directory(self):
        """Ensure the download directory exists"""
        os.makedirs(self.download_dir, exist_ok=True)
        logger.info(f"Download directory: {self.download_dir}")
    
    async def run_automation(self) -> List[str]:
        """
        Run the call logs download automation
        Returns list of URIs/paths to downloaded files
        """
        artifacts = []
        
        try:
            logger.info("Starting call logs automation...")
            
            # Get initial file list to detect new downloads
            initial_files = set(self._get_download_files())
            
            # Run the automation
            await self.downloader.download_call_logs()
            
            # Wait a bit for files to be fully downloaded
            await asyncio.sleep(5)
            
            # Get new files that were downloaded
            final_files = set(self._get_download_files())
            new_files = final_files - initial_files
            
            if new_files:
                artifacts = list(new_files)
                logger.info(f"Downloaded {len(artifacts)} files: {artifacts}")
            else:
                # If no new files detected, return status info
                artifacts = [f"export_requested_{datetime.now().strftime('%Y%m%d_%H%M%S')}"]
                logger.info("Export request completed (files may be sent via email)")
            
            return artifacts
            
        except Exception as e:
            logger.error(f"Automation failed: {str(e)}")
            raise AutomationError(f"Call logs automation failed: {str(e)}")
    
    def _get_download_files(self) -> List[str]:
        """Get list of files in download directory"""
        try:
            if not os.path.exists(self.download_dir):
                return []
            
            files = []
            for file in os.listdir(self.download_dir):
                if file.endswith(('.csv', '.xlsx', '.xls')):
                    file_path = os.path.join(self.download_dir, file)
                    files.append(file_path)
            
            return files
            
        except Exception as e:
            logger.warning(f"Error reading download directory: {str(e)}")
            return []
    
    async def cleanup_old_files(self, max_age_hours: int = 24):
        """
        Clean up old downloaded files
        """
        try:
            if not os.path.exists(self.download_dir):
                return
            
            current_time = datetime.now()
            removed_count = 0
            
            for file in os.listdir(self.download_dir):
                file_path = os.path.join(self.download_dir, file)
                if os.path.isfile(file_path):
                    file_age = current_time - datetime.fromtimestamp(os.path.getmtime(file_path))
                    
                    if file_age.total_seconds() > (max_age_hours * 3600):
                        os.remove(file_path)
                        removed_count += 1
                        logger.info(f"Removed old file: {file}")
            
            if removed_count > 0:
                logger.info(f"Cleaned up {removed_count} old files")
                
        except Exception as e:
            logger.warning(f"Error during cleanup: {str(e)}")

# Global service instance
_automation_service = None

def get_automation_service() -> CallLogsAutomationService:
    """Get or create the automation service instance"""
    global _automation_service
    if _automation_service is None:
        _automation_service = CallLogsAutomationService()
    return _automation_service

async def run_export() -> List[str]:
    """
    Main function called by FastAPI to run the export
    Returns list of artifact URIs
    """
    service = get_automation_service()
    
    # Run cleanup before starting new export
    await service.cleanup_old_files()
    
    # Run the automation
    artifacts = await service.run_automation()
    
    return artifacts

# For backward compatibility with the original template
def run_export_sync() -> List[str]:
    """
    Synchronous wrapper for the export function
    (Note: This will still be async internally)
    """
    return asyncio.run(run_export())