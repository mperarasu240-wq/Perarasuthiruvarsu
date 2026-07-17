import paramiko, sys
ssh = paramiko.SSHClient()
ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
try:
    ssh.connect('68.178.168.196', username='ailearner', password='Rpsitaids#1', timeout=20)
    stdin, stdout, stderr = ssh.exec_command('echo CONNECTED && whoami && uname -a')
    out = stdout.read().decode().strip()
    err = stderr.read().decode().strip()
    result = f'SUCCESS:\n{out}\n'
    if err: result += f'STDERR:\n{err}\n'
    ssh.close()
except paramiko.AuthenticationException:
    result = 'AUTH_FAILED: Wrong username or password'
except Exception as e:
    result = f'ERROR: {type(e).__name__}: {e}'

with open('ssh_result.txt', 'w') as f:
    f.write(result)
print(result)
