import datetime
import os
import subprocess

def run_git(args, cwd):
    # Runs a git command with: error checking (check=True),
    # captures stdout/stderr instead of printing (capture_output=True),
    # and decodes output as text instead of bytes (text=True)
    return subprocess.run(["git"] + args, cwd=cwd, check=True, capture_output=True, text=True)


def get_short_commit_hash(cwd):
    # Gets the short hash of the current HEAD commit in the given repo directory
    return run_git(["rev-parse", "--short", "HEAD"], cwd=cwd).stdout.strip()


def create_debug_tag(tag_prefix, cwd):
    # Creates a debug tag in the format: debug/{prefix}/{timestamp}
    # Timestamp is formatted as YYYYMMDD_HHMMSS
    timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    tag_name = f"debug/{tag_prefix}/{timestamp}"
    run_git(["tag", tag_name], cwd)
    return tag_name


def git_commit(msg, file_version_dir):
    # Stages all changes (`git add .`) and commits with a message.
    # `--allow-empty` allows commits even if there are no changes (useful for marking checkpoints).
    run_git(["add", "."], cwd=file_version_dir)
    run_git(["commit", "--allow-empty", "-m", msg], cwd=file_version_dir)


def is_on_master_branch(cwd):
    # Returns True if current branch is 'master'
    # Uses `--abbrev-ref` to get branch name instead of full ref
    return run_git(["rev-parse", "--abbrev-ref", "HEAD"], cwd=cwd).stdout.strip() == "master"

def git_commit_based_on_dependencies(msg, dependencies):
    if dependencies.git_commit:
        git_commit( msg, dependencies.file_version_dir )

def find_commit_by_message(message, cwd):
    result = run_git(
        ["log", "--grep", message, "--format=%H", "-n", "1"], cwd=cwd
    ).stdout.strip()

    if not result:
        raise Exception(f"no commit message {message} found")

    return result

def remove_non_git_files(dir_path):
    # Loops through files in the given directory, and removes them if they're not part of git (i.e., not `.git`)
    for entry in os.listdir(dir_path):
        full_path = os.path.join(dir_path, entry)
        if os.path.isfile(full_path) and not entry.endswith('.git'):
            os.remove(full_path)