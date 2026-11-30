import json
import os
import subprocess
import hashlib
import time
from pathlib import Path

BASE_DIR = Path(r"C:\Users\Abdulmalik\Desktop\maki-study")
VAULT_DIR = BASE_DIR / "data" / "academic_vault"
INVENTORY_PATH = Path(r"C:\Users\Abdulmalik\.gemini\antigravity\brain\96568d36-798d-47f4-82dd-0192fa483330\scratch\academic_inventory.json")
MANIFEST_PATH = BASE_DIR / "data" / "vault_manifest.json"

def calculate_sha256(filepath: Path) -> str:
    h = hashlib.sha256()
    with open(filepath, "rb") as f:
        while chunk := f.read(65536):
            h.update(chunk)
    return h.hexdigest()

def sync_academic_vault():
    print(f"=== SYNCING ACADEMIC RESOURCES TO LOCAL VAULT ===")
    print(f"Target Vault: {VAULT_DIR}")
    VAULT_DIR.mkdir(parents=True, exist_ok=True)
    
    if not INVENTORY_PATH.exists():
        print(f"Error: Inventory not found at {INVENTORY_PATH}")
        return
        
    with open(INVENTORY_PATH, "r", encoding="utf-8") as f:
        data = json.load(f)
        
    files = data.get("files", [])
    print(f"Total files to synchronize: {len(files)}")
    
    manifest = []
    success_count = 0
    skipped_count = 0
    failed_count = 0

    for i, item in enumerate(files, 1):
        file_id = item["id"]
        rel_path = item["path"]
        name = item["name"]
        expected_size = item["size"]
        top_folder = item["top_level_folder"]
        
        target_file = VAULT_DIR / rel_path
        target_file.parent.mkdir(parents=True, exist_ok=True)
        
        # Check if already downloaded
        if target_file.exists() and target_file.stat().st_size == expected_size and expected_size > 0:
            print(f"[{i}/{len(files)}] [EXISTS] {rel_path} ({expected_size / (1024*1024):.2f} MB)")
            file_hash = calculate_sha256(target_file)
            manifest.append({
                **item,
                "local_path": str(target_file),
                "sha256": file_hash,
                "status": "ready"
            })
            skipped_count += 1
            continue
            
        print(f"[{i}/{len(files)}] [DOWNLOADING] {name} ({expected_size / (1024*1024):.2f} MB)...")
        cmd = f'gdrive readonly download "{file_id}" --out "{str(target_file)}"'
        try:
            subprocess.run(cmd, check=True, shell=True, capture_output=True, text=True)
            if target_file.exists():
                file_hash = calculate_sha256(target_file)
                manifest.append({
                    **item,
                    "local_path": str(target_file),
                    "sha256": file_hash,
                    "status": "downloaded"
                })
                success_count += 1
                print(f"   ✓ Downloaded: {target_file.name} (SHA-256: {file_hash[:12]}...)")
            else:
                print(f"   ✗ File missing after download command: {name}")
                failed_count += 1
        except subprocess.CalledProcessError as e:
            print(f"   ✗ Download failed for {name}: {e.stderr.strip() if e.stderr else str(e)}")
            failed_count += 1
        except Exception as e:
            print(f"   ✗ Exception downloading {name}: {e}")
            failed_count += 1

        time.sleep(0.05) # gentle pacing

    with open(MANIFEST_PATH, "w", encoding="utf-8") as f:
        json.dump({
            "synced_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            "total_files": len(files),
            "success": success_count,
            "already_present": skipped_count,
            "failed": failed_count,
            "items": manifest
        }, f, indent=2)

    print(f"\n=== SYNC SUMMARY ===")
    print(f"Total: {len(files)} | Newly Downloaded: {success_count} | Already Present: {skipped_count} | Failed: {failed_count}")
    print(f"Manifest written to: {MANIFEST_PATH}")

if __name__ == "__main__":
    sync_academic_vault()
