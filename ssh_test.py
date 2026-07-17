"""Quick SSH auth test with multiple usernames"""
import paramiko

password = 'rpsitaids#1'
host = '68.178.168.196'
usernames = ['root', 'ailearner']

for user in usernames:
    ssh = paramiko.SSHClient()
    ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    try:
        ssh.connect(host, username=user, password=password, timeout=15)
        stdin, stdout, stderr = ssh.exec_command('whoami && uname -a && cat /etc/os-release 2>/dev/null | head -3')
        out = stdout.read().decode().strip()
        print(f"[SUCCESS] user={user}")
        print(out)
        ssh.close()
        break
    except paramiko.AuthenticationException:
        print(f"[FAIL] user={user} - Authentication denied")
    except Exception as e:
        print(f"[ERROR] user={user} - {type(e).__name__}: {e}")
    finally:
        try:
            ssh.close()
        except:
            pass
