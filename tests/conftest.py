from __future__ import annotations

import sys
from pathlib import Path
import site

SRC = Path(__file__).resolve().parents[1] / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

for site_path in site.getsitepackages():
    if site_path not in sys.path:
        sys.path.append(site_path)
