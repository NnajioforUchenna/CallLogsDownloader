import asyncio
import os
import logging
from playwright.async_api import async_playwright
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class CallLogsDownloader:
    def __init__(self):
        self.email = os.getenv('PRESSONE_EMAIL', 'code2stories@gmail.com')
        self.password = os.getenv('PRESSONE_PASSWORD', 'Secret12?')
        self.base_url = 'https://pressone.africa/'
        self.call_records_url = 'https://web.pressone.africa/managers/call-records'
        # Set headless mode based on environment
        self.is_production = os.getenv('ENVIRONMENT') == 'production'
        self.headless = self.is_production  # headless=True in production, False in development
        
    async def download_call_logs(self):
        """
        Downloads call logs from PressOne using automated browser interaction
        """
        async with async_playwright() as p:
            # Launch browser with environment-appropriate settings
            if self.is_production:
                # Production: headless mode with additional args for Cloud Run
                browser = await p.chromium.launch(
                    headless=True,
                    args=['--no-sandbox', '--disable-dev-shm-usage', '--disable-gpu']
                )
            else:
                # Development: visible browser with slow motion for debugging
                browser = await p.chromium.launch(headless=False, slow_mo=1000)
            page = await browser.new_page()
            
            try:
                # Set timeout for the entire operation (5 minutes)
                page.set_default_timeout(300000)
                
                logger.info("Navigating to PressOne login page...")
                await page.goto(self.base_url)
                
                # Click login link
                await page.get_by_role("link", name="Login").click()
                await page.wait_for_url("**/sign-in", timeout=15000)
                
                logger.info("Filling login credentials...")
                # Fill email
                await page.get_by_role("textbox", name="Enter your email address").click()
                await page.get_by_role("textbox", name="Enter your email address").fill(self.email)
                
                # Fill password
                await page.get_by_role("textbox", name="Enter a password").click()
                await page.get_by_role("textbox", name="Enter a password").fill(self.password)
                
                # Attempt login with retry logic
                login_successful = await self._attempt_login(page)
                
                if not login_successful:
                    raise Exception("Login failed after multiple attempts - please check network connection and credentials")
                
                # Verify we're in the right place
                current_url = page.url
                if "/managers" not in current_url:
                    raise Exception(f"Login may have failed - current URL: {current_url}")
                
                logger.info("Login successful, navigating to call records...")
                
                # Navigate to Call Logs page directly
                await page.goto(self.call_records_url)
                await page.wait_for_selector('button:has-text("Export CSV")', timeout=10000)
                
                logger.info("Initiating CSV export...")
                await page.get_by_role("button", name="Export CSV").click()
                await page.wait_for_selector('[role="dialog"]', timeout=10000)
                
                # Select "Last 7 days" option
                await page.locator('[role="dialog"] >> text="Last 7 days"').click()
                await page.get_by_role("button", name="Export", exact=True).click()
                
                # Wait for confirmation dialog
                await asyncio.sleep(2)
                await page.wait_for_selector('button:has-text("Confirm"), [role="dialog"] button:has-text("Confirm")', timeout=15000)
                
                logger.info("Confirming export...")
                # Try multiple selector approaches for the popup dialog button
                confirm_button = page.locator('button:has-text("Confirm & Send"), button:has-text("Confirm and Send"), button:has-text("Confirm")').first
                await confirm_button.wait_for(timeout=10000)
                await confirm_button.click()
                
                logger.info("Call logs export completed successfully!")
                
                # Optional: Wait a bit to see the result
                await asyncio.sleep(3)
                
            except Exception as e:
                logger.error(f"Error during call logs download: {str(e)}")
                raise
            finally:
                await browser.close()
    
    async def _attempt_login(self, page):
        """
        Attempts login with retry logic
        Returns True if successful, False otherwise
        """
        max_attempts = 3
        
        for attempt in range(1, max_attempts + 1):
            try:
                logger.info(f"Login attempt {attempt}/{max_attempts}")
                
                # Check if page is still available
                if page.is_closed():
                    logger.warning('Page has been closed, stopping login attempts')
                    return False
                
                # Click login button
                await page.get_by_role("button", name="Complete sign in").click()
                
                # Wait for navigation with longer timeout
                await page.wait_for_url("**/managers/**", timeout=60000, wait_until="networkidle")
                logger.info("Login successful!")
                return True
                
            except Exception as error:
                logger.warning(f"Login attempt {attempt}/{max_attempts} timed out: {str(error)}")
                
                # Check if we're still on sign-in page
                current_url = page.url
                if "sign-in" in current_url:
                    try:
                        # Check if login is still processing
                        is_processing = await page.locator('button:has-text("Complete sign in") >> progressbar').is_visible()
                        
                        if is_processing and attempt < max_attempts:
                            logger.info('Login still processing, waiting longer...')
                            continue
                        elif not is_processing and attempt < max_attempts:
                            logger.info('Retrying login...')
                            continue
                    except:
                        # If we can't check processing state, just continue
                        if attempt < max_attempts:
                            continue
                else:
                    # We're on a different page, might have succeeded
                    logger.info("Redirected to different page, login may have succeeded")
                    return True
        
        return False

async def main():
    """
    Main function to run the call logs downloader
    """
    try:
        downloader = CallLogsDownloader()
        await downloader.download_call_logs()
        logger.info("Call logs download automation completed successfully!")
    except Exception as e:
        logger.error(f"Automation failed: {str(e)}")
        raise

if __name__ == "__main__":
    asyncio.run(main())