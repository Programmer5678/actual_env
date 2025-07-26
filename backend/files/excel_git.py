import subprocess

def git_commit(msg, file_version_dir):
    try:
        subprocess.run(["git", "add", "."],  cwd=file_version_dir, check=True)
        subprocess.run(["git", "commit", "--allow-empty", "-m", msg], cwd=file_version_dir, check=True)
        
    except subprocess.CalledProcessError as e:
        if e.returncode == 1:
            print("nothing to commit")
        else:
            raise Exception(f"Git commit failed: {e}")

def git_commit_based_on_dependencies(msg, dependencies):
    if dependencies.git_commit:
        git_commit( msg, dependencies.file_version_dir )