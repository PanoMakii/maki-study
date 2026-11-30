import os
from pathlib import Path

vault = Path(__file__).resolve().parent.parent.parent / "data" / "academic_vault"
files = [f for f in vault.rglob("*") if f.is_file() and f.name != ".gitkeep"]
total_bytes = sum(f.stat().st_size for f in files)

print(f"Total files in vault: {len(files)} / 37")
print(f"Total size downloaded: {total_bytes / (1024*1024):.2f} MB")
for f in sorted(files, key=lambda x: str(x)):
    rel = f.relative_to(vault)
    print(f"  {str(rel):<60} | {f.stat().st_size / (1024*1024):6.2f} MB")
