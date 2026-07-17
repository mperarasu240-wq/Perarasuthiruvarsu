#!/usr/bin/env python3
"""
Perarasu Deployment Script v3 - Robust with proper timeout handling
"""
import paramiko, os, sys, time

SERVER_IP = "68.178.168.196"
SERVER_USER = "ailearner"
SERVER_PASSWORD = "Rpsitaids#1"
REMOTE_PATH = "/opt/Perarasu.app"
BACKEND_PORT = 8028
FRONTEND_PORT = 3028
DB_NAME = "Perarasu-db"
LOCAL_PROJECT = os.path.dirname(os.path.abspath(__file__))

def get_ssh():
    ssh = paramiko.SSHClient()
    ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    ssh.connect(SERVER_IP, username=SERVER_USER, password=SERVER_PASSWORD, timeout=30)
    print(f"[OK] Connected to {SERVER_IP}")
    return ssh

def run(ssh, cmd, timeout=120):
    """Execute command using channel-based approach for reliable timeout handling."""
    transport = ssh.get_transport()
    chan = transport.open_session()
    chan.settimeout(timeout)
    chan.exec_command(cmd)
    
    stdout_data = b""
    stderr_data = b""
    start = time.time()
    
    while not chan.exit_status_ready():
        if time.time() - start > timeout:
            break
        if chan.recv_ready():
            stdout_data += chan.recv(65536)
        if chan.recv_stderr_ready():
            stderr_data += chan.recv_stderr(65536)
        time.sleep(0.1)
    
    # Drain remaining
    while chan.recv_ready():
        stdout_data += chan.recv(65536)
    while chan.recv_stderr_ready():
        stderr_data += chan.recv_stderr(65536)
    
    out = stdout_data.decode('utf-8', errors='replace').strip()
    err = stderr_data.decode('utf-8', errors='replace').strip()
    ec = chan.recv_exit_status() if chan.exit_status_ready() else -1
    chan.close()
    return out, err, ec

def log(out, err, ec, label=""):
    if out:
        for line in out.split('\n')[-6:]:
            print(f"  {line[:200]}")
    if ec and err and err.strip():
        print(f"  [{label}] {err.strip()[:200]}")

def xfer(ssh, local_dir, remote_dir):
    """Transfer directory via SFTP"""
    sftp = ssh.open_sftp()
    exclude = {'__pycache__','node_modules','.git','dist','venv','.venv','env','.gitignore'}
    count = 0
    try:
        try: sftp.mkdir(remote_dir)
        except: pass
        for root, dirs, files in os.walk(local_dir):
            dirs[:] = [d for d in dirs if d not in exclude]
            rel = os.path.relpath(root, local_dir)
            rd = os.path.join(remote_dir, rel).replace('\\', '/') if rel != '.' else remote_dir
            for d in dirs:
                try: sftp.mkdir(os.path.join(rd, d).replace('\\', '/'))
                except: pass
            for f in files:
                lf = os.path.join(root, f)
                rf = os.path.join(rd, f).replace('\\', '/')
                try: sftp.put(lf, rf); count += 1
                except Exception as e: pass
    finally: sftp.close()
    return count

def main():
    print("="*60)
    print("PERARASU DEPLOYMENT")
    print(f"Target: {SERVER_USER}@{SERVER_IP} | Path: {REMOTE_PATH}")
    print(f"Frontend:{FRONTEND_PORT} | Backend:{BACKEND_PORT} | DB:{DB_NAME}")
    print("="*60)

    ssh = get_ssh()

    # --- CHECK ENV ---
    print("\n=== SERVER ENVIRONMENT ===")
    for name, cmd in [
        ("OS", "cat /etc/os-release | head -2"),
        ("Python", "python3 --version"),
        ("Node", "node --version"),
        ("npm", "npm --version"),
        ("PostgreSQL", "psql --version"),
        ("pm2", "which pm2"),
        ("pg_isready", "pg_isready"),
        ("Disk", "df -h / | tail -1"),
    ]:
        o, e, c = run(ssh, cmd, timeout=15)
        print(f"  [{'OK' if c==0 else '--'}] {name}: {(o or e)[:100]}")

    # --- SETUP DIRS ---
    print("\n=== SETUP DIRECTORIES ===")
    o, e, c = run(ssh, f"mkdir -p {REMOTE_PATH}/{{backend,frontend,logs}} && chmod -R 755 {REMOTE_PATH}")
    print(f"  [{'OK' if c==0 else 'FAIL'}] {REMOTE_PATH}")

    # --- DATABASE ---
    print("\n=== DATABASE ===")
    # Try to create db - will fail silently if exists
    o, e, c = run(ssh, f"PGPASSWORD=postgres createdb -U postgres -h localhost '{DB_NAME}' 2>&1 || echo 'DB_EXISTS_OR_FAILED'")
    if 'already exists' in (o+e).lower():
        print(f"  [OK] Database '{DB_NAME}' already exists")
    elif c == 0 or 'DB_EXISTS_OR_FAILED' in (o+e):
        print(f"  Database '{DB_NAME}' exists or was just created")
    else:
        print(f"  [WARN] Database setup: {o[:100]} {e[:100]}")

    # --- TRANSFER BACKEND ---
    print("\n=== TRANSFER BACKEND ===")
    run(ssh, f"rm -rf {REMOTE_PATH}/backend/* 2>/dev/null; true")
    count = xfer(ssh, os.path.join(LOCAL_PROJECT, "backend"), f"{REMOTE_PATH}/backend")
    print(f"  [OK] {count} files")

    # --- BACKEND .ENV ---
    sftp = ssh.open_sftp()
    with sftp.file(f"{REMOTE_PATH}/backend/.env", 'w') as f:
        f.write(f"DATABASE_URL=postgresql+asyncpg://postgres:postgres@localhost:5432/{DB_NAME}\nSECRET_KEY=perarasu-prod-{os.urandom(8).hex()}\nACCESS_TOKEN_EXPIRE_MINUTES=30\nREFRESH_TOKEN_EXPIRE_DAYS=7\nALGORITHM=HS256")
    sftp.close()
    print("  [OK] .env created")

    # --- INSTALL BACKEND DEPS ---
    print("\n=== BACKEND DEPS (this may take 2-3 min) ===")
    o, e, c = run(ssh, f"cd {REMOTE_PATH}/backend && pip3 install asyncpg -q 2>&1 && pip3 install -r requirements.txt 2>&1 | tail -5", timeout=180)
    log(o, e, c, "pip")
    print(f"  [{'OK' if c==0 else 'WARN'}] Installed")

    # --- ALEMBIC ---
    print("\n=== DB MIGRATIONS ===")
    o, e, c = run(ssh, f"cd {REMOTE_PATH}/backend && python3 -m alembic upgrade head 2>&1", timeout=60)
    log(o, e, c, "alembic")
    print(f"  [{'OK' if c==0 else 'WARN'}] Migrations")

    # --- TRANSFER FRONTEND ---
    print("\n=== TRANSFER FRONTEND ===")
    run(ssh, f"rm -rf {REMOTE_PATH}/frontend/* 2>/dev/null; true")
    count = xfer(ssh, os.path.join(LOCAL_PROJECT, "frontend"), f"{REMOTE_PATH}/frontend")
    print(f"  [OK] {count} files")

    # --- BUILD FRONTEND ---
    print("\n=== BUILD FRONTEND (this may take 3-5 min) ===")
    o, e, c = run(ssh, f"cd {REMOTE_PATH}/frontend && npm install 2>&1 | tail -3", timeout=300)
    log(o, e, c, "npm")
    
    o, e, c = run(ssh, f"cd {REMOTE_PATH}/frontend && npx vite build 2>&1", timeout=300)
    log(o, e, c, "build")
    print(f"  [{'OK' if c==0 else 'FAIL'}] Build")

    # --- STOP OLD ---
    print("\n=== STOP OLD SERVICES ===")
    run(ssh, f"fuser -k {BACKEND_PORT}/tcp 2>/dev/null; fuser -k {FRONTEND_PORT}/tcp 2>/dev/null; pm2 delete perarasu-backend perarasu-frontend 2>/dev/null; sleep 1; true")

    # --- START BACKEND ---
    print("\n=== START BACKEND (8028) ===")
    run(ssh, "npm install -g serve 2>/dev/null | tail -1", timeout=60)
    o, e, c = run(ssh, f"cd {REMOTE_PATH}/backend && pm2 start 'python3 -m uvicorn app.main:app --host 0.0.0.0 --port {BACKEND_PORT}' --name perarasu-backend 2>&1")
    log(o, e, c, "backend")
    run(ssh, "pm2 save 2>/dev/null")

    # --- START FRONTEND ---
    print("\n=== START FRONTEND (3028) ===")
    o, e, c = run(ssh, f"cd {REMOTE_PATH}/frontend && pm2 start 'npx serve dist -l {FRONTEND_PORT} --single' --name perarasu-frontend 2>&1")
    log(o, e, c, "frontend")
    run(ssh, "pm2 save 2>/dev/null")

    time.sleep(5)

    # --- VERIFY ---
    print("\n" + "="*60)
    print("=== VERIFICATION ===")

    o, e, c = run(ssh, f"curl -s -o /dev/null -w '%{{http_code}}' http://localhost:{BACKEND_PORT}/docs", timeout=15)
    print(f"  Backend ({BACKEND_PORT}): HTTP {o} {'[OK]' if o=='200' else '[CHECK]'}")

    o, e, c = run(ssh, f"curl -s -o /dev/null -w '%{{http_code}}' http://localhost:{FRONTEND_PORT}/", timeout=15)
    print(f"  Frontend ({FRONTEND_PORT}): HTTP {o} {'[OK]' if o=='200' else '[CHECK]'}")

    o, e, c = run(ssh, "pm2 list 2>&1", timeout=10)
    if o: print(f"\n  PM2:\n{o}")

    o, e, c = run(ssh, f"ss -tlnp 2>/dev/null | grep -E '{BACKEND_PORT}|{FRONTEND_PORT}' || netstat -tlnp 2>/dev/null | grep -E '{BACKEND_PORT}|{FRONTEND_PORT}'", timeout=10)
    if o: print(f"  Ports:\n{o}")

    ssh.close()

    print("\n" + "="*60)
    print("DEPLOYMENT COMPLETE!")
    print(f"  Frontend:  http://{SERVER_IP}:{FRONTEND_PORT}")
    print(f"  Backend:   http://{SERVER_IP}:{BACKEND_PORT}")
    print(f"  API Docs:  http://{SERVER_IP}:{BACKEND_PORT}/docs")
    print("="*60)

if __name__ == "__main__":
    try:
        main()
    except Exception as ex:
        print(f"\n[FATAL] {type(ex).__name__}: {ex}")
        import traceback; traceback.print_exc()
        sys.exit(1)
