#!/usr/bin/env python3
"""
Test script to validate the FastAPI integration
"""
import asyncio
import sys
from fastapi.testclient import TestClient

def test_imports():
    """Test that all modules can be imported"""
    print("Testing imports...")
    
    try:
        # Test core modules
        import app
        print("✅ app.py - OK")
        
        import automation
        print("✅ automation.py - OK")
        
        from download_call_logs_automation import CallLogsDownloader
        print("✅ download_call_logs_automation.py - OK")
        
        return True
        
    except Exception as e:
        print(f"❌ Import failed: {e}")
        return False

def test_fastapi_app():
    """Test FastAPI app creation and basic endpoints"""
    print("\nTesting FastAPI app...")
    
    try:
        from app import app
        client = TestClient(app)
        
        # Test health endpoint
        response = client.get("/healthz")
        if response.status_code == 200:
            print("✅ Health endpoint - OK")
        else:
            print(f"❌ Health endpoint failed - Status: {response.status_code}")
            return False
        
        # Test API documentation
        response = client.get("/docs")
        if response.status_code == 200:
            print("✅ API docs endpoint - OK")
        else:
            print(f"❌ API docs endpoint failed - Status: {response.status_code}")
            return False
            
        return True
        
    except Exception as e:
        print(f"❌ FastAPI test failed: {e}")
        return False

def test_automation_service():
    """Test automation service initialization"""
    print("\nTesting automation service...")
    
    try:
        from automation import get_automation_service, CallLogsAutomationService
        
        service = get_automation_service()
        if isinstance(service, CallLogsAutomationService):
            print("✅ Automation service - OK")
        else:
            print("❌ Automation service creation failed")
            return False
        
        # Test download directory creation
        if hasattr(service, 'download_dir'):
            print("✅ Download directory configured - OK")
        else:
            print("❌ Download directory not configured")
            return False
            
        return True
        
    except Exception as e:
        print(f"❌ Automation service test failed: {e}")
        return False

async def test_async_functions():
    """Test async function syntax"""
    print("\nTesting async functions...")
    
    try:
        from automation import run_export
        
        # Just test that the function exists and is async
        import inspect
        if inspect.iscoroutinefunction(run_export):
            print("✅ Async export function - OK")
        else:
            print("❌ Export function is not async")
            return False
            
        return True
        
    except Exception as e:
        print(f"❌ Async functions test failed: {e}")
        return False

def main():
    print("CallLogs Uploader API Integration Test")
    print("=" * 50)
    
    # Run tests
    tests = [
        test_imports(),
        test_fastapi_app(),
        test_automation_service(),
        asyncio.run(test_async_functions())
    ]
    
    if all(tests):
        print("\n🎉 All integration tests passed!")
        print("\nNext steps:")
        print("1. Configure .env with your PressOne credentials")
        print("2. Install Playwright browsers: playwright install chromium")
        print("3. Start the server: python start_server.py")
        print("4. Test the API: curl http://localhost:8000/healthz")
        print("5. Run automation: curl -X POST http://localhost:8000/run")
    else:
        print("\n❌ Some integration tests failed. Please fix the issues above.")
        sys.exit(1)

if __name__ == "__main__":
    main()