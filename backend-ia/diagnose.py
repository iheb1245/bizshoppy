#!/usr/bin/env python3
"""
BizShoppy Chatbot Backend Diagnostic Script
Checks if all dependencies are installed and the backend can start
"""

import sys
import subprocess

def check_python_version():
    """Check if Python 3.9+ is installed"""
    if sys.version_info < (3, 9):
        print(f"❌ Python 3.9+ required, but you have {sys.version}")
        return False
    print(f"✅ Python version: {sys.version}")
    return True

def check_dependencies():
    """Check if all required packages are installed"""
    required_packages = [
        'flask',
        'flask_cors',
        'groq',
        'python-dotenv',
        'mysql-connector-python',
        'redis'
    ]
    
    print("\n📦 Checking dependencies...")
    all_installed = True
    
    for package in required_packages:
        try:
            __import__(package.replace('-', '_'))
            print(f"  ✅ {package}")
        except ImportError:
            print(f"  ❌ {package} NOT INSTALLED")
            all_installed = False
    
    if not all_installed:
        print("\n📥 Install missing packages with:")
        print("   pip install -r requirements.txt")
    
    return all_installed

def check_env_file():
    """Check if .env file exists and has required variables"""
    import os
    
    print("\n🔐 Checking environment variables...")
    
    if not os.path.exists('.env'):
        print("  ⚠️  .env file not found. Creating template...")
        create_env_template()
        return False
    
    required_vars = [
        'GROQ_API_KEY',
        'DB_HOST',
        'DB_USER',
        'DB_PASSWORD',
        'DB_NAME'
    ]
    
    with open('.env', 'r') as f:
        env_content = f.read()
    
    all_found = True
    for var in required_vars:
        if var in env_content:
            print(f"  ✅ {var}")
        else:
            print(f"  ❌ {var} NOT SET")
            all_found = False
    
    return all_found

def create_env_template():
    """Create a template .env file"""
    template = """# BizShoppy AI Chatbot Backend Configuration

# Flask
FLASK_ENV=development
FLASK_DEBUG=True

# Groq API (Get from https://console.groq.com)
GROQ_API_KEY=your_groq_api_key_here
GROQ_MODEL=llama-3.3-70b-versatile
MAX_TOKENS=1000
TEMPERATURE=0.7

# Frontend URL
FRONTEND_URL=http://localhost:3000

# MySQL Database
DB_HOST=localhost
DB_USER=root
DB_PASSWORD=your_mysql_password
DB_NAME=bizshoppy
DB_PORT=3306

# Redis Cache
REDIS_HOST=localhost
REDIS_PORT=6379
REDIS_DB=0
CACHE_EXPIRY=3600
"""
    with open('.env', 'w') as f:
        f.write(template)
    print("  ✅ Created .env template. Please fill in the values!")

def test_imports():
    """Test if the main app imports work"""
    print("\n📝 Testing imports...")
    try:
        from config import get_config
        print("  ✅ config.py imports successfully")
        
        config = get_config()
        print(f"  ✅ Configuration loaded (ENV: {config.ENV})")
        
        return True
    except Exception as e:
        print(f"  ❌ Import error: {e}")
        return False

def main():
    """Run all diagnostics"""
    print("=" * 60)
    print("BizShoppy Chatbot Backend Diagnostic")
    print("=" * 60)
    
    checks = [
        ("Python Version", check_python_version),
        ("Dependencies", check_dependencies),
        ("Environment", check_env_file),
        ("Imports", test_imports)
    ]
    
    results = []
    for name, check_func in checks:
        try:
            result = check_func()
            results.append((name, result))
        except Exception as e:
            print(f"❌ {name} check failed: {e}")
            results.append((name, False))
    
    print("\n" + "=" * 60)
    print("Diagnostic Summary")
    print("=" * 60)
    
    all_passed = True
    for name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{name}: {status}")
        if not result:
            all_passed = False
    
    print("=" * 60)
    
    if all_passed:
        print("\n✅ All checks passed! You can start the server with:")
        print("   python -m flask run --port 5000")
    else:
        print("\n❌ Some checks failed. Please fix the issues above.")
        sys.exit(1)

if __name__ == '__main__':
    main()
