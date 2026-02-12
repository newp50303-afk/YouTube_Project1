import os
import sys

def create_directories():
    """Create necessary directories"""
    directories = [
        'data',
        'data/videos',
        'data/audio',
        'data/thumbnails',
        'data/temp',
        'data/embeddings',
        'logs',
        'assets/fonts',
        'assets/templates',
        'assets/footage'
    ]
    
    for directory in directories:
        os.makedirs(directory, exist_ok=True)
        print(f"✓ Created directory: {directory}")

def initialize_database():
    """Initialize the database"""
    from backend.models.database import init_db
    from backend.utils.config_loader import load_config
    
    config = load_config('config.yaml')
    init_db(config['database']['path'])
    print("✓ Database initialized")

def create_env_file():
    """Create .env file if it doesn't exist"""
    if not os.path.exists('.env'):
        with open('.env.example', 'r') as f:
            content = f.read()
        with open('.env', 'w') as f:
            f.write(content)
        print("✓ Created .env file (remember to add your API keys)")
    else:
        print("✓ .env file already exists")

def check_dependencies():
    """Check if required dependencies are installed"""
    print("\nChecking dependencies...")
    
    # Check Python packages
    required_packages = [
        'flask',
        'sqlalchemy',
        'apscheduler',
        'sentence_transformers',
        'edge_tts',
        'ffmpeg'
    ]
    
    missing = []
    for package in required_packages:
        try:
            __import__(package.replace('-', '_'))
            print(f"✓ {package} installed")
        except ImportError:
            missing.append(package)
            print(f"✗ {package} NOT installed")
    
    if missing:
        print(f"\nMissing packages: {', '.join(missing)}")
        print("Run: pip install -r requirements.txt")
        return False
    
    return True

def check_external_tools():
    """Check if external tools are available"""
    print("\nChecking external tools...")
    
    # Check FFmpeg
    try:
        import subprocess
        subprocess.run(['ffmpeg', '-version'], 
                      stdout=subprocess.DEVNULL, 
                      stderr=subprocess.DEVNULL)
        print("✓ FFmpeg installed")
    except FileNotFoundError:
        print("✗ FFmpeg NOT installed")
        print("  Download: https://www.ffmpeg.org/download.html")
    
    # Check Ollama
    try:
        import requests
        response = requests.get('http://localhost:11434/api/tags', timeout=2)
        if response.status_code == 200:
            print("✓ Ollama running")
        else:
            print("⚠ Ollama not responding correctly")
    except:
        print("✗ Ollama NOT running")
        print("  Download: https://ollama.ai/download")
        print("  Then run: ollama pull llama3.2:3b")

def main():
    print("=" * 60)
    print("YouTube Network Manager - Setup")
    print("=" * 60)
    
    # Create directories
    print("\n1. Creating directories...")
    create_directories()
    
    # Create .env file
    print("\n2. Setting up environment...")
    create_env_file()
    
    # Initialize database
    print("\n3. Initializing database...")
    try:
        initialize_database()
    except Exception as e:
        print(f"✗ Error initializing database: {e}")
    
    # Check dependencies
    print("\n4. Checking dependencies...")
    dependencies_ok = check_dependencies()
    
    # Check external tools
    print("\n5. Checking external tools...")
    check_external_tools()
    
    print("\n" + "=" * 60)
    print("Setup Complete!")
    print("=" * 60)
    
    if dependencies_ok:
        print("\n✓ All Python dependencies installed")
    else:
        print("\n⚠ Some Python dependencies missing - install them first")
    
    print("\nNext steps:")
    print("1. Edit .env file and add your Pexels API key")
    print("2. Make sure Ollama is running: ollama serve")
    print("3. Start the application: python app.py")
    print("4. Open browser: http://localhost:5000")
    print("\n" + "=" * 60)

if __name__ == '__main__':
    main()
