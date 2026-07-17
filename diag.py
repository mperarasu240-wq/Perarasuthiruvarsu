"""Diagnose deployment issues"""
import paramiko, time

ssh = paramiko.SSHClient()
ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
ssh.connect('68.178.168.196', username='ailearner', password='Rpsitaids#1', timeout=20)

# Clean stray PM2 entries
print("=== CLEAN STRAY PM2 ===")
stdin, stdout, stderr = ssh.exec_command('pm2 delete 11 12 2>/dev/null; sleep 1; pm2 list 2>&1')
print(stdout.read().decode(errors='replace'))

# Backend logs
print("\n=== BACKEND LOGS ===")
stdin, stdout, stderr = ssh.exec_command('pm2 logs perarasu-backend --lines 40 --nostream 2>&1; cat /root/.pm2/logs/perarasu-backend-out*.log 2>/dev/null | tail -40; cat /home/ailearner/.pm2/logs/perarasu-backend-out*.log 2>/dev/null | tail -40')
print(stdout.read().decode(errors='replace'))

# Check if port is open
print("\n=== PORTS ===")
stdin, stdout, stderr = ssh.exec_command('ss -tlnp 2>/dev/null | grep -E "8028|3028" || netstat -tlnp 2>/dev/null | grep -E "8028|3028"')
print(stdout.read().decode(errors='replace'))

# Test backend directly
print("\n=== TEST BACKEND ===")
stdin, stdout, stderr = ssh.exec_command('curl -sv http://localhost:8028/docs 2>&1 | head -30')
print(stdout.read().decode(errors='replace'))

# Check venv and app
print("\n=== CHECK APP ===")
stdin, stdout, stderr = ssh.exec_command('ls /opt/Perarasu.app/backend/venv/bin/python3 2>&1; /opt/Perarasu.app/backend/venv/bin/python3 -c "from app.main import app; print(\"OK\")" 2>&1')
print(stdout.read().decode(errors='replace'))

# Check dist folder
print("\n=== CHECK FRONTEND DIST ===")
stdin, stdout, stderr = ssh.exec_command('ls /opt/Perarasu.app/frontend/dist/ 2>&1 | head -10')
print(stdout.read().decode(errors='replace'))

ssh.close()
print("\nDONE")
