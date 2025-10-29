# src/tfagent/utils/git.py
import subprocess
from pathlib import Path

def clone_repo(url: str, path: Path):
    if path.exists():
        subprocess.run(["rm", "-rf", str(path)], check=True)
    path.mkdir(parents=True, exist_ok=True)
    subprocess.run(["git", "clone", "--depth", "1", url, str(path)], check=True, cwd=path.parent)

def commit_and_push(path: Path, message: str):
    subprocess.run(["git", "-C", str(path), "add", "."], check=True)
    subprocess.run(["git", "-C", str(path), "commit", "-m", message], check=True)
    subprocess.run(["git", "-C", str(path), "push"], check=True)
