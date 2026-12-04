"""One-command launcher for the Streamlit prototype.

Install requirements first, then run:
    python run.py
"""

from pathlib import Path
import subprocess
import sys


def main() -> None:
    """Start Streamlit with app.py from the correct project directory."""
    project_directory = Path(__file__).resolve().parent
    app_file = project_directory / "app.py"
    command = [
        sys.executable,
        "-m",
        "streamlit",
        "run",
        str(app_file),
        "--server.address=127.0.0.1",
        "--server.port=8501",
    ]
    subprocess.run(command, cwd=project_directory, check=True)


if __name__ == "__main__":
    main()
