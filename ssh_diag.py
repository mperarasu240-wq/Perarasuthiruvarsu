"""SSH Diagnostic Script"""
import paramiko
import socket
import sys
import os

results = []

# 1. Check socket connectivity
results.append("=== SOCKET TEST ===")
sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
sock.settimeout(10)
try:
    sock.connect(('68.178.168.196', 22))
    banner = sock.recv(1024)
    results.append(f"Port 22 OPEN - Banner: {banner.decode().strip()!r}")
    sock.close()
except Exception as e:
    results.append(f"Port 22 CLOSED/ERROR: {e}")

# 2. Try SSH with password
results.append("\n=== SSH AUTH TEST ===")
ssh = paramiko.SSHClient()
ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
try:
    ssh.connect('68.178.168.196', username='ailearner', password='rpsitaids#1', timeout=20)
    results.append("AUTH SUCCESS!")
    stdin, stdout, stderr = ssh.exec_command('whoami && uname -a')
    results.append(f"WHOAMI: {stdout.read().decode().strip()}")
    ssh.close()
except paramiko.AuthenticationException as e:
    results.append(f"AUTH FAILED: {e}")
except Exception as e:
    results.append(f"CONNECTION ERROR: {type(e).__name__}: {e}")

# 3. Check if SSH keys exist
results.append("\n=== SSH KEY CHECK ===")
ssh_dir = os.path.expanduser("~/.ssh")
if os.path.isdir(ssh_dir):
    results.append(f".ssh dir exists at {ssh_dir}")
    for f in os.listdir(ssh_dir):
        results.append(f"  {f}")
else:
    results.append("No .ssh directory found")

# Write all results
output = '\n'.join(results)
with open('ssh_diag.txt', 'w') as f:
    f.write(output)
print(output)
