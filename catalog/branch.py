"""Reads and writes the output branches: build/main, and build/pr-N on request.

An output branch has one commit without a history, and is replaced as a whole. It needs
nothing but Python and git, so the job that may write installs nothing.

---
architecture: [ARCH-OUTPUT-01]
"""

import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

_TARGET = re.compile(r"main|pr-[1-9][0-9]*")
_BOT = {
    "GIT_AUTHOR_NAME": "github-actions[bot]",
    "GIT_AUTHOR_EMAIL": "41898282+github-actions[bot]@users.noreply.github.com",
}
_BOT |= {name.replace("AUTHOR", "COMMITTER"): value for name, value in _BOT.items()}


def write(folder: Path, target: str, repository: Path = Path()) -> str:
    """Replace the output branch of a target by this folder, and return its name."""
    if not _TARGET.fullmatch(target):
        raise ValueError(f"Give main or pr-N, not {target!r}.")
    if not (folder / "README.md").exists():
        raise ValueError(f"{folder} has no output.")
    branch = f"build/{target}"
    with tempfile.TemporaryDirectory() as temporary:
        # An index of its own, so that the sources stay as they are.
        env = {**os.environ, **_BOT, "GIT_INDEX_FILE": str(Path(temporary, "index"))}

        def git(*arguments: str) -> str:
            command = ["git", "-C", str(repository), *arguments]
            return subprocess.run(
                command, env=env, check=True, stdout=subprocess.PIPE, text=True
            ).stdout.strip()

        git(f"--work-tree={folder.resolve()}", "add", "--all", "--force", ".")
        commit = git("commit-tree", git("write-tree"), "-m", f"Output of {target}")
        git("push", "--quiet", "--force", "origin", f"{commit}:refs/heads/{branch}")
    return branch


def read(target: str, repository: Path = Path()) -> dict[str, bytes]:
    """Return the files of an output branch; nothing when there is no such branch."""
    git = ["git", "-C", str(repository)]
    branch = f"refs/heads/build/{target}"
    found = subprocess.run(
        [*git, "ls-remote", "origin", branch], check=True, stdout=subprocess.PIPE
    )
    if not found.stdout:
        return {}
    subprocess.run([*git, "fetch", "-q", "--depth=1", "origin", branch], check=True)
    commit = subprocess.run(
        [*git, "rev-parse", "FETCH_HEAD"], check=True, stdout=subprocess.PIPE, text=True
    ).stdout.strip()

    def output(*arguments: str) -> bytes:
        command = [*git, *arguments]
        return subprocess.run(command, check=True, stdout=subprocess.PIPE).stdout

    paths = output("ls-tree", "-r", "-z", "--name-only", "--full-tree", commit)
    return {
        path: output("show", f"{commit}:{path}")
        for path in paths.decode().split("\0")
        if path
    }


if __name__ == "__main__":
    print("Wrote", write(Path(sys.argv[1]), sys.argv[2]))
