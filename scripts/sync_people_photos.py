"""Refresh web portraits when their local originals are newer."""
import os
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import NamedTemporaryFile

ROOT = Path(__file__).resolve().parents[1]
ORIGINALS = ROOT / "images/people"
WEB = ROOT / "images/web/people"


def sync():
    if not ORIGINALS.is_dir():
        return  # Clean checkouts contain the web copies.
    updates = []
    for source in sorted(ORIGINALS.iterdir()):
        if not source.is_file() or source.suffix.lower() not in {".jpg", ".jpeg", ".png"}:
            continue
        name = source.name.replace("bren-case", "brynn-case")
        target = WEB / (Path(name).with_suffix(".jpg") if source.suffix.lower() == ".png" else name)
        if target.is_file() and source.stat().st_mtime_ns > target.stat().st_mtime_ns:
            updates.append((source, target))
    if not updates:
        return

    try:
        from PIL import Image, ImageOps
    except ModuleNotFoundError:
        # RStudio and the terminal can resolve python3 to different installations.
        for directory in os.get_exec_path():
            python = shutil.which("python3", path=directory)
            if python and subprocess.run([python, "-c", "import PIL"], capture_output=True).returncode == 0:
                subprocess.run([python, str(Path(__file__).resolve())], check=True)
                return
        raise SystemExit("Install Pillow with python3 -m pip install Pillow to refresh web portraits.")

    for source, target in updates:
        with Image.open(source) as original:
            photo = ImageOps.exif_transpose(original).convert("RGB")
            photo.thumbnail((1000, 1000), Image.Resampling.LANCZOS)
            with NamedTemporaryFile(dir=WEB, suffix=".jpg", delete=False) as temporary:
                pending = Path(temporary.name)
            try:
                photo.save(pending, quality=82, optimize=True, progressive=True)
                pending.chmod(0o644)
                pending.replace(target)
            finally:
                pending.unlink(missing_ok=True)
        print(f"Updated web portrait: {target.name}")


if __name__ == "__main__":
    sync()
