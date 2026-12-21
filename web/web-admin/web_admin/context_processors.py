from pathlib import Path
from django.conf import settings


def asset_version(request):
    css_path = Path(settings.BASE_DIR) / "web" / "shared-ui" / "static" / "css" / "app.css"
    js_path = Path(settings.BASE_DIR) / "web" / "shared-ui" / "static" / "js" / "main.js"
    try:
        version = int(max(css_path.stat().st_mtime, js_path.stat().st_mtime))
    except OSError:
        version = 1
    return {"asset_version": version}

