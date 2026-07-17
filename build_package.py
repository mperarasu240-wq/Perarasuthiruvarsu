#!/usr/bin/env python3
"""
Build the Perarasu deployment ZIP package.
Run: python build_package.py
Output: perarasu-deploy.zip
"""
import os
import zipfile
import sys

PROJECT_DIR = os.path.dirname(os.path.abspath(__file__))
OUTPUT_ZIP = os.path.join(PROJECT_DIR, "perarasu-deploy.zip")

def create_zip():
    print("Building perarasu-deploy.zip ...")
    
    with zipfile.ZipFile(OUTPUT_ZIP, 'w', zipfile.ZIP_DEFLATED) as zf:
        
        # ---- setup.sh ----
        setup_path = os.path.join(PROJECT_DIR, "setup.sh")
        zf.write(setup_path, "setup.sh")
        print(f"  + setup.sh")
        
        # ---- backend (excluding __pycache__, .pyc, .git, env) ----
        backend_dir = os.path.join(PROJECT_DIR, "backend")
        for root, dirs, files in os.walk(backend_dir):
            # Skip unwanted dirs
            dirs[:] = [d for d in dirs if d not in ('__pycache__', '.git', 'env', 'venv', '.venv', 'node_modules')]
            for f in files:
                if f.endswith('.pyc') or f.startswith('.DS_Store'):
                    continue
                full_path = os.path.join(root, f)
                arc_name = os.path.relpath(full_path, PROJECT_DIR).replace('\\', '/')
                # Ensure it goes under backend/ in the zip
                zf.write(full_path, arc_name)
        print(f"  + backend/ (all source files)")
        
        # ---- frontend (excluding node_modules, .git, dist) ----
        frontend_dir = os.path.join(PROJECT_DIR, "frontend")
        for root, dirs, files in os.walk(frontend_dir):
            dirs[:] = [d for d in dirs if d not in ('node_modules', '.git', 'dist', '__pycache__')]
            for f in files:
                if f.endswith('.pyc') or f.startswith('.DS_Store'):
                    continue
                full_path = os.path.join(root, f)
                arc_name = os.path.relpath(full_path, PROJECT_DIR).replace('\\', '/')
                zf.write(full_path, arc_name)
        print(f"  + frontend/ (source, excluding node_modules)")
    
    size_mb = os.path.getsize(OUTPUT_ZIP) / (1024 * 1024)
    print(f"\n[DONE] {OUTPUT_ZIP} ({size_mb:.2f} MB)")
    print("\n--- NEXT STEPS ---")
    print(f"1. Copy perarasu-deploy.zip to server: scp perarasu-deploy.zip user@68.178.168.196:/tmp/")
    print(f"2. SSH into server: ssh user@68.178.168.196")
    print(f"3. Run: cd /tmp && unzip perarasu-deploy.zip && chmod +x setup.sh && sudo bash setup.sh")

if __name__ == '__main__':
    create_zip()
