#!/usr/bin/env python3
"""
Test script to validate the CallLogsDownloader setup
"""
import sys
import importlib.util

def test_imports():
    """Test that all required modules can be imported"""
    required_modules = [
        'asyncio',
        'os', 
        'logging',
        'dotenv'
    ]
    
    print("Testing imports...")
    for module in required_modules:
        try:
            if module == 'dotenv':
                import dotenv
            else:
                __import__(module)
            print(f"✅ {module} - OK")
        except ImportError as e:
            print(f"❌ {module} - FAILED: {e}")
            return False
    
    # Test playwright import separately as it needs installation
    try:
        from playwright.async_api import async_playwright
        print("✅ playwright - OK")
    except ImportError as e:
        print(f"⚠️  playwright - MISSING: {e}")
        print("Run: pip install playwright && playwright install chromium")
        return False
    
    return True

def test_script_syntax():
    """Test that the main script has valid syntax"""
    print("\nTesting script syntax...")
    try:
        import download_call_logs_automation
        print("✅ download_call_logs_automation.py - OK")
        return True
    except Exception as e:
        print(f"❌ download_call_logs_automation.py - FAILED: {e}")
        return False

def main():
    print("CallLogsDownloader Setup Test")
    print("=" * 40)
    
    imports_ok = test_imports()
    syntax_ok = test_script_syntax()
    
    if imports_ok and syntax_ok:
        print("\n🎉 All tests passed! Ready to run automation.")
        print("\nNext steps:")
        print("1. Copy .env.example to .env and fill in your credentials")
        print("2. Run: python download_call_logs_automation.py")
    else:
        print("\n❌ Some tests failed. Please fix the issues above.")
        sys.exit(1)

if __name__ == "__main__":
    main()