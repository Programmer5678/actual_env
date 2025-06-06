import subprocess

def git_commit(msg, file_version_dir):
    try:
        subprocess.run(["git", "commit","-a", "-m", msg],cwd=file_version_dir , check=True)
    except subprocess.CalledProcessError as e:
        if e.returncode == 1:
            print("nothing to commit")
        else:
            raise Exception(f"Git commit failed: {e}")
