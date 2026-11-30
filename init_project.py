import os
from pathlib import Path

base = Path(r"C:\Users\Abdulmalik\Desktop\maki-study")

directories = [
    base / "backend" / "app" / "models",
    base / "backend" / "app" / "services",
    base / "backend" / "app" / "routers",
    base / "data" / "academic_vault",
    base / "data" / "db",
    base / "data" / "extracted_images",
    base / "data" / "exported_pdfs",
    base / "frontend",
]

for d in directories:
    d.mkdir(parents=True, exist_ok=True)
    gitkeep = d / ".gitkeep"
    if not gitkeep.exists() and "app" not in str(d):
        gitkeep.touch()

# Also create __init__.py files in backend packages
(base / "backend" / "app" / "__init__.py").touch()
(base / "backend" / "app" / "models" / "__init__.py").touch()
(base / "backend" / "app" / "services" / "__init__.py").touch()
(base / "backend" / "app" / "routers" / "__init__.py").touch()

print("Project directories created successfully at:", base)
