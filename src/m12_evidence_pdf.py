"""Save the evidence log page as AI_Evidence_Log.pdf, using Edge or Chrome."""
from pathlib import Path
import os, shutil, subprocess, sys, tempfile

ROOT = Path(__file__).resolve().parent.parent
places = [Path(os.environ.get(v, "")) / p for v in ("ProgramFiles", "ProgramFiles(x86)", "LOCALAPPDATA") if os.environ.get(v)
          for p in ("Microsoft/Edge/Application/msedge.exe", "Google/Chrome/Application/chrome.exe")]
exe = next((str(p) for p in places if p.exists()), None) or shutil.which("google-chrome") or shutil.which("chromium")
if not exe:
    sys.exit("Edge or Chrome not found. Open site/evidence-log.html, press Ctrl+P and choose Save as PDF.")
out = ROOT / "AI_Evidence_Log.pdf"
out.unlink(missing_ok=True)
with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
    extra = ["--no-sandbox"] if os.name != "nt" else []
    subprocess.run([exe, "--headless=new", "--disable-gpu", *extra, f"--user-data-dir={tmp}", "--no-pdf-header-footer",
                    f"--print-to-pdf={out}", (ROOT / "site/evidence-log.html").as_uri()], check=False, timeout=120,
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
print("saved", out.name) if out.exists() else sys.exit("The PDF was not made. Close Edge and Chrome, then try again.")
