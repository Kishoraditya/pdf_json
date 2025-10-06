#!/usr/bin/env python3
"""
Setup script for PDF-JSON Processor MVP
This script helps initialize the development environment
"""

import os
import sys
import subprocess
import shutil
from pathlib import Path


def run_command(command, cwd=None, check=True):
    """Run a shell command and handle errors"""
    print(f"Running: {command}")
    try:
        result = subprocess.run(
            command, 
            shell=True, 
            cwd=cwd, 
            check=check,
            capture_output=True,
            text=True
        )
        if result.stdout:
            print(result.stdout)
        return result
    except subprocess.CalledProcessError as e:
        print(f"Error running command: {command}")
        print(f"Error output: {e.stderr}")
        if check:
            sys.exit(1)
        return e


def check_prerequisites():
    """Check if required tools are installed"""
    print("🔍 Checking prerequisites...")
    
    required_tools = {
        'python': 'python --version',
        'docker': 'docker --version',
        'node': 'node --version',
        'git': 'git --version'
    }
    
    missing_tools = []
    
    for tool, command in required_tools.items():
        result = run_command(command, check=False)
        if result.returncode != 0:
            missing_tools.append(tool)
        else:
            print(f"✅ {tool} is installed")
    
    if missing_tools:
        print(f"❌ Missing required tools: {', '.join(missing_tools)}")
        print("Please install the missing tools and run this script again.")
        sys.exit(1)
    
    print("✅ All prerequisites are installed")


def setup_python_environment():
    """Set up Python virtual environment and install dependencies"""
    print("\n🐍 Setting up Python environment...")
    
    backend_dir = Path("backend")
    if not backend_dir.exists():
        print("❌ Backend directory not found")
        return
    
    # Create virtual environment if it doesn't exist
    venv_path = backend_dir / "venv"
    if not venv_path.exists():
        print("Creating virtual environment...")
        run_command("python -m venv venv", cwd=backend_dir)
    
    # Determine activation script based on OS
    if os.name == 'nt':  # Windows
        activate_script = venv_path / "Scripts" / "activate.bat"
        pip_path = venv_path / "Scripts" / "pip"
    else:  # Unix/Linux/MacOS
        activate_script = venv_path / "bin" / "activate"
        pip_path = venv_path / "bin" / "pip"
    
    # Install requirements
    requirements_file = backend_dir / "requirements" / "base.txt"
    if requirements_file.exists():
        print("Installing Python dependencies...")
        run_command(f'"{pip_path}" install -r requirements/base.txt', cwd=backend_dir)
    else:
        print("❌ Requirements file not found")
    
    print("✅ Python environment setup complete")


def setup_docker_services():
    """Start Docker services"""
    print("\n🐳 Setting up Docker services...")
    
    if not Path("docker-compose.yml").exists():
        print("❌ docker-compose.yml not found")
        return
    
    print("Starting Docker services...")
    run_command("docker-compose up -d postgres redis minio")
    
    print("✅ Docker services started")


def setup_environment_file():
    """Create .env file from template"""
    print("\n⚙️ Setting up environment configuration...")
    
    env_example = Path(".env.example")
    env_file = Path(".env")
    
    if env_example.exists() and not env_file.exists():
        print("Creating .env file from template...")
        shutil.copy(env_example, env_file)
        print("⚠️ Please edit .env file with your actual configuration values")
    elif env_file.exists():
        print("✅ .env file already exists")
    else:
        print("❌ .env.example file not found")
    
    print("✅ Environment configuration setup complete")


def run_django_setup():
    """Run Django migrations and create superuser"""
    print("\n🚀 Setting up Django...")
    
    backend_dir = Path("backend")
    if not backend_dir.exists():
        print("❌ Backend directory not found")
        return
    
    # Determine Python executable in virtual environment
    if os.name == 'nt':  # Windows
        python_path = backend_dir / "venv" / "Scripts" / "python"
    else:  # Unix/Linux/MacOS
        python_path = backend_dir / "venv" / "bin" / "python"
    
    manage_py = backend_dir / "manage.py"
    if not manage_py.exists():
        print("❌ manage.py not found")
        return
    
    print("Running Django migrations...")
    run_command(f'"{python_path}" manage.py makemigrations', cwd=backend_dir)
    run_command(f'"{python_path}" manage.py migrate', cwd=backend_dir)
    
    print("✅ Django setup complete")
    print("💡 To create a superuser, run: python manage.py createsuperuser")


def print_next_steps():
    """Print instructions for next steps"""
    print("\n🎉 Setup complete! Next steps:")
    print("1. Edit .env file with your AWS credentials and other settings")
    print("2. Start the Django development server:")
    print("   cd backend")
    print("   python manage.py runserver")
    print("3. Create a superuser account:")
    print("   python manage.py createsuperuser")
    print("4. Access the admin interface at http://localhost:8000/admin/")
    print("5. Deploy Lambda functions using Terraform (see infrastructure/terraform/)")
    print("\n📚 See README.md for detailed documentation")


def main():
    """Main setup function"""
    print("🚀 PDF-JSON Processor MVP Setup")
    print("=" * 40)
    
    try:
        check_prerequisites()
        setup_environment_file()
        setup_docker_services()
        setup_python_environment()
        run_django_setup()
        print_next_steps()
        
    except KeyboardInterrupt:
        print("\n❌ Setup interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Setup failed with error: {str(e)}")
        sys.exit(1)


if __name__ == "__main__":
    main()
