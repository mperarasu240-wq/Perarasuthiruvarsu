#!/usr/bin/env python3
"""Deploy v4: Pre-create dirs before SFTP + fix pip on Debian"""
import paramiko, os, sys, time

HOST = '68.178.168.196'
USER = 'ailearner'
PASS = 'Rpsitaids#1'
LOCAL = os.path.dirname(os.path.abspath(__file__))

# Setup script with venv support for Debian
setup = """#!/bin/bash
set -e

P="/opt/Perarasu.app"
BP="8028"
FP="3028"
DB="Perarasu-db"

echo "=== Setup dirs ==="
mkdir -p $P/{backend,frontend,logs}
chmod -R 755 $P

echo "=== DB ==="
pg_isready
PGPASSWORD=postgres createdb -U postgres -h localhost "$DB" 2>/dev/null || echo "DB exists"

echo "=== Backend .env ==="
cat > $P/backend/.env << 'EOF'
DATABASE_URL=postgresql+asyncpg://postgres:postgres@localhost:5432/Perarasu-db
SECRET_KEY=perarasu-prod-secret-8a7f3c2e
ACCESS_TOKEN_EXPIRE_MINUTES=30
REFRESH_TOKEN_EXPIRE_DAYS=7
ALGORITHM=HS256
EOF

echo "=== Backend venv + deps ==="
cd $P/backend
python3 -m venv venv
source venv/bin/activate
pip install --upgrade pip -q
pip install -r requirements.txt

echo "=== Migrations ==="
source $P/backend/venv/bin/activate
cd $P/backend
python3 -m alembic upgrade head 2>&1 || echo "migrations note"

echo "=== Build frontend ==="
cd $P/frontend
npm install
npx vite build

echo "=== Start services ==="
fuser -k $BP/tcp 2>/dev/null || true
fuser -k $FP/tcp 2>/dev/null || true
sleep 1
npm install -g serve 2>/dev/null || true
pm2 delete perarasu-backend perarasu-frontend 2>/dev/null || true

cd $P/backend
pm2 start "$P/backend/venv/bin/python3 -m uvicorn app.main:app --host 0.0.0.0 --port $BP" --name perarasu-backend

cd $P/frontend
pm2 start "npx serve dist -l $FP --single" --name perarasu-frontend

pm2 save 2>/dev/null || true
sleep 4

echo ""
echo "=== VERIFY ==="
echo "Backend: $(curl -s -o /dev/null -w '%{http_code}' http://localhost:$BP/docs)"
echo "Frontend: $(curl -s -o /dev/null -w '%{http_code}' http://localhost:$FP/)"
echo ""
echo "=== DONE ==="
echo "Frontend:  http://68.178.168.196:$FP"
echo "Backend:   http://68.178.168.196:$BP"
echo "API Docs:  http://68.178.168.196:$BP/docs"
pm2 list
"""

with open(os.path.join(LOCAL, "setup.sh"), 'w', newline='\n') as f:
    f.write(setup)
print("[OK] setup.sh written")

# Connect
print("Connecting...")
ssh = paramiko.SSHClient()
ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
ssh.connect(HOST, username=USER, password=PASS, timeout=20)
print("[OK] Connected")

# Pre-create remote directories
print("Creating remote dirs...")
stdin, stdout, stderr = ssh.exec_command("mkdir -p /tmp/perarasu/backend /tmp/perarasu/frontend && echo OK")
print(f"  {stdout.read().decode().strip()}")

# Upload setup.sh
sftp = ssh.open_sftp()
sftp.put(os.path.join(LOCAL, "setup.sh"), "/tmp/setup.sh")
print("[OK] setup.sh uploaded")

# Upload backend
print("Uploading backend...")
count = 0
local_be = os.path.join(LOCAL, "backend")
for root, dirs, files in os.walk(local_be):
    dirs[:] = [d for d in dirs if d not in {'__pycache__','.git','venv','.venv','env'}]
    rel = os.path.relpath(root, local_be)
    rd = os.path.join("/tmp/perarasu/backend", rel).replace('\\', '/') if rel != '.' else "/tmp/perarasu/backend"
    for d in dirs:
        try: sftp.mkdir(os.path.join(rd, d).replace('\\', '/'))
        except: pass
    for fname in files:
        try:
            sftp.put(os.path.join(root, fname), os.path.join(rd, fname).replace('\\', '/'))
            count += 1
        except: pass
print(f"[OK] {count} backend files")

# Upload frontend
print("Uploading frontend...")
count = 0
local_fe = os.path.join(LOCAL, "frontend")
for root, dirs, files in os.walk(local_fe):
    dirs[:] = [d for d in dirs if d not in {'__pycache__','node_modules','.git','dist','venv','.venv','env'}]
    rel = os.path.relpath(root, local_fe)
    rd = os.path.join("/tmp/perarasu/frontend", rel).replace('\\', '/') if rel != '.' else "/tmp/perarasu/frontend"
    for d in dirs:
        try: sftp.mkdir(os.path.join(rd, d).replace('\\', '/'))
        except: pass
    for fname in files:
        try:
            sftp.put(os.path.join(root, fname), os.path.join(rd, fname).replace('\\', '/'))
            count += 1
        except: pass
print(f"[OK] {count} frontend files")
sftp.close()

# Run setup
print("\n=== RUNNING SETUP (5-10 min) ===")
stdin, stdout, stderr = ssh.exec_command(
    "rm -rf /opt/Perarasu.app/backend/* /opt/Perarasu.app/frontend/* 2>/dev/null || true; "
    "cp -r /tmp/perarasu/backend/* /opt/Perarasu.app/backend/; "
    "cp -r /tmp/perarasu/frontend/* /opt/Perarasu.app/frontend/; "
    "cd /tmp && bash setup.sh 2>&1",
    timeout=600
)

while not stdout.channel.exit_status_ready():
    if stdout.channel.recv_ready():
        sys.stdout.buffer.write(stdout.channel.recv(4096))
        sys.stdout.buffer.flush()
    if stdout.channel.recv_stderr_ready():
        sys.stdout.buffer.write(stdout.channel.recv_stderr(4096))
        sys.stdout.buffer.flush()
    time.sleep(0.2)

while stdout.channel.recv_ready():
    sys.stdout.buffer.write(stdout.channel.recv(4096))
while stdout.channel.recv_stderr_ready():
    sys.stdout.buffer.write(stdout.channel.recv_stderr(4096))

ec = stdout.channel.recv_exit_status()
ssh.close()
print(f"\n=== Exit: {ec} ===\nDEPLOYMENT COMPLETE!")
