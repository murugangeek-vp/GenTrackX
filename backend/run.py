import os
import sys
import subprocess
import shutil

def setup_venv():
    print("=== Phase 1: Environment Auto-Setup ===")
    venv_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "venv")
    requirements_file = os.path.join(os.path.dirname(os.path.abspath(__file__)), "requirements.txt")
    
    if not os.path.exists(venv_dir):
        print(f"Creating Python virtual environment at '{venv_dir}'...")
        subprocess.run([sys.executable, "-m", "venv", venv_dir], check=True)
    else:
        print("Python virtual environment already exists.")

    # Determine pip path based on OS
    if os.name == "nt":
        pip_path = os.path.join(venv_dir, "Scripts", "pip.exe")
        python_path = os.path.join(venv_dir, "Scripts", "python.exe")
    else:
        pip_path = os.path.join(venv_dir, "bin", "pip")
        python_path = os.path.join(venv_dir, "bin", "python")

    print("Installing requirements from requirements.txt...")
    subprocess.run([pip_path, "install", "-r", requirements_file], check=True)
    
    return python_path

def seed_database(python_path):
    print("\n=== Phase 2: Seeding Enterprise Database ===")
    seed_script = os.path.join(os.path.dirname(os.path.abspath(__file__)), "app", "core", "seed.py")
    subprocess.run([python_path, seed_script], check=True)

def run_server(python_path):
    print("\n=== Phase 3: Starting FastAPI Application Server ===")
    main_module = "backend.app.main:app"
    print(f"Running Uvicorn server on http://localhost:8000...")
    
    # Run uvicorn using the virtual environment's python executable
    cmd = [python_path, "-m", "uvicorn", main_module, "--host", "0.0.0.0", "--port", "8000", "--reload"]
    subprocess.run(cmd)

if __name__ == "__main__":
    try:
        python_exec = setup_venv()
        seed_database(python_exec)
        run_server(python_exec)
    except KeyboardInterrupt:
        print("\nFastAPI application stopped by user.")
    except Exception as e:
        print(f"\nFatal error during startup: {str(e)}")
        sys.exit(1)
