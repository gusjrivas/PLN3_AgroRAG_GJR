"""Genera el informe técnico V3: inserta las figuras SVG y lo imprime a PDF con Chrome/Edge.

Uso: python docs/entrega/build_informe_v3.py [salida.pdf]
Requiere Chrome o Edge instalado (se usa --headless --print-to-pdf) y conexión a Google Fonts
para cargar DM Sans (sin conexión usa Segoe UI/Arial).
"""
from __future__ import annotations

import subprocess
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import figuras_v3 as f  # noqa: E402

here = Path(__file__).parent
tpl = (here / "informe-tecnico_V3.template.html").read_text(encoding="utf-8")
figs = {"{{FIG_ARQ}}": f.fig_arquitectura(), "{{FIG_FLUJO}}": f.fig_flujo(), "{{FIG_ING}}": f.fig_ingesta(),
        "{{FIG_DEP}}": f.fig_despliegue(), "{{FIG_TRZ}}": f.fig_trazas(), "{{FIG_E1}}": f.fig_e1()}
for k, v in figs.items():
    tpl = tpl.replace(k, v)
html_path = here / "informe-tecnico_V3.html"
html_path.write_text(tpl, encoding="utf-8")

out = Path(sys.argv[1] if len(sys.argv) > 1 else "output/pdf/agro-rag-informe_V3.pdf").resolve()
out.parent.mkdir(parents=True, exist_ok=True)
browsers = [r"C:\Program Files\Google\Chrome\Application\chrome.exe",
            r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"]
exe = next((b for b in browsers if Path(b).exists()), None)
if exe is None:
    sys.exit("No se encontró Chrome ni Edge")
subprocess.run([exe, "--headless=new", "--disable-gpu", "--no-pdf-header-footer", "--virtual-time-budget=15000",
                f"--print-to-pdf={out}", html_path.as_uri()], check=True, timeout=120)
time.sleep(1)
print("guardado", out)
