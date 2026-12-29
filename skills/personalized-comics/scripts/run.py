"""Start the bundled CLI with uv or an isolated Python environment."""
from pathlib import Path
import importlib.util
import shutil
import subprocess
import sys
import venv


def main():
    script = Path(__file__).resolve().with_name("comic.py")
    args = [str(script), *sys.argv[1:]]
    if shutil.which("uv"):
        return subprocess.call(["uv", "run", "--script", *args])
    if sys.version_info < (3, 10):
        sys.exit("Install Python 3.10+ or uv to run the comic tools.")
    modules = ("PIL", "pypdf", "reportlab")
    if all(importlib.util.find_spec(m) for m in modules):
        return subprocess.call([sys.executable, *args])
    cache = Path.home() / ".cache" / "personalized-comics" / sys.implementation.cache_tag
    exe = cache / ("Scripts/python.exe" if sys.platform == "win32" else "bin/python")
    if not exe.exists():
        venv.create(cache, with_pip=True)
    if subprocess.call([str(exe), "-c", "import PIL, pypdf, reportlab"], stderr=subprocess.DEVNULL):
        subprocess.check_call([str(exe), "-m", "pip", "install",
                               "pillow>=12,<13", "pypdf>=6,<7", "reportlab>=4,<5"])
    return subprocess.call([str(exe), *args])


if __name__ == "__main__":
    sys.exit(main())
