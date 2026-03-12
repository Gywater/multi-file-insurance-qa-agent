"""
Launch Streamlit Application

Start the insurance intelligent Q&A assistant with proper encoding
"""
import sys
import subprocess
from pathlib import Path

# Get project root
project_root = Path(__file__).parent.parent.parent
venv_python = project_root / "venv" / "Scripts" / "python.exe"

def main():
    """Launch Streamlit application"""
    print("=" * 60)
    print("Insurance Intelligent Q&A Assistant Launcher")
    print("=" * 60)
    print()

    if not venv_python.exists():
        print("Error: Virtual environment not found!")
        print(f"Expected location: {venv_python}")
        print()
        print("Please run setup_venv.bat first.")
        input("Press Enter to exit...")
        return 1

    print("Starting Streamlit application...")
    print(f"Python: {venv_python}")
    print(f"App: {project_root / 'app.py'}")
    print()
    print("The application will open in your browser at:")
    print("http://localhost:8501")
    print()
    print("Press Ctrl+C to stop the server")
    print("-" * 60)
    print()

    try:
        subprocess.run(
            [str(venv_python), "-m", "streamlit", "run", "app.py",
             "--server.port", "8501",
             "--server.address", "localhost",
             "--server.headless", "true"],
            cwd=project_root,
            check=True
        )
    except KeyboardInterrupt:
        print("\nApplication stopped.")
    except Exception as e:
        print(f"Error starting application: {e}")
        return 1

    return 0

if __name__ == "__main__":
    sys.exit(main())
