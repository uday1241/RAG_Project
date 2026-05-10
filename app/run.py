import os
import sys
import subprocess
from pathlib import Path

# Setup paths
PROJECT_ROOT = Path(__file__).resolve().parent

if __name__ == "__main__":
    ui_script = PROJECT_ROOT / "frontend" / "app.py"
    
    env_vars = os.environ.copy()
    env_vars["PYTHONPATH"] = str(PROJECT_ROOT) + os.pathsep + env_vars.get("PYTHONPATH", "")
    
    subprocess.run([sys.executable, "-m", "streamlit", "run", str(ui_script)], env=env_vars)
