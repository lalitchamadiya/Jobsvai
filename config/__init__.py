import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

# Expose each hyphenated domain module under web/ as an importable Python root.
WEB_MODULES = (
    "public-website",
    "candidate-panel",
    "employer-panel",
    "web-admin",
)

for module_dir in WEB_MODULES:
    module_path = str(BASE_DIR / "web" / module_dir)
    if module_path not in sys.path:
        sys.path.insert(0, module_path)

