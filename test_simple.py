#!/usr/bin/env python3
"""
Simple test to validate basic functionality without external dependencies
"""
import sys
import os
import asyncio
import inspect

def test_basic_imports():
    """Test that all core modules can be imported"""
    print("Testing basic imports...")
    
    try:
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

def test_classes_and_functions():
    """Test that main classes and functions exist"""
    print("\nTesting classes and functions...")
    
    try:
        from automation import CallLogsAutomationService, run_export
        from download_call_logs_automation import CallLogsDownloader
        
        # Test class instantiation
        service = CallLogsAutomationService()
        print("✅ CallLogsAutomationService - OK")
        
        downloader = CallLogsDownloader()
        print("✅ CallLogsDownloader - OK")
        
        # Test function signatures
        if inspect.iscoroutinefunction(run_export):
            print("✅ run_export is async - OK")
        else:
            print("❌ run_export should be async")
            return False
        
        return True
        
    except Exception as e:
        print(f"❌ Class/function test failed: {e}")
        return False

def test_fastapi_creation():
    """Test FastAPI app creation"""
    print("\nTesting FastAPI app creation...")
    
    try:
        from app import app
        from fastapi import FastAPI
        
        if isinstance(app, FastAPI):
            print("✅ FastAPI app created - OK")
        else:
            print("❌ App is not a FastAPI instance")
            return False
        
        # Check if routes are registered
        routes = [route.path for route in app.routes]
        expected_routes = ["/healthz", "/run", "/run-async"]
        
        for route in expected_routes:
            if route in routes:
                print(f"✅ Route {route} - OK")
            else:
                print(f"❌ Route {route} missing")
                return False
        
        return True
        
    except Exception as e:
        print(f"❌ FastAPI creation test failed: {e}")
        return False

def test_environment_setup():
    """Test environment and file structure"""
    print("\nTesting environment setup...")
    
    required_files = [
        'app.py',
        'automation.py',
        'download_call_logs_automation.py',
        'requirements.txt',
        '.env.example'
    ]
    
    for file in required_files:
        if os.path.exists(file):
            print(f"✅ {file} - OK")
        else:
            print(f"❌ {file} - Missing")
            return False
    
    return True

def main():
    print("CallLogs Uploader Simple Integration Test")
    print("=" * 50)
    
    # Run tests
    tests = [
        test_environment_setup(),
        test_basic_imports(),
        test_classes_and_functions(),
        test_fastapi_creation()
    ]
    
    if all(tests):
        print("\n🎉 All basic tests passed!")
        print("\nThe CallLogs Uploader API is ready!")
        print("\nUsage:")
        print("1. Copy .env.example to .env and configure credentials")
        print("2. Install dependencies: pip install -r requirements.txt")
        print("3. Install Playwright: playwright install chromium")
        print("4. Start server: python start_server.py")
        print("   OR: python app.py")
        print("   OR: uvicorn app:app --reload")
        print("\nAPI Endpoints:")
        print("• GET  /healthz     - Health check")
        print("• POST /run         - Run export (synchronous)")
        print("• POST /run-async   - Run export (background)")
        print("• GET  /status/{id} - Check background job status")
        print("• GET  /docs        - Interactive API documentation")
        
    else:
        print("\n❌ Some tests failed. Please fix the issues above.")
        sys.exit(1)

if __name__ == "__main__":
    main()