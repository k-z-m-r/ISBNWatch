"""Check that versions written in several places agree, failing if any don't."""

import re
import sys
from pathlib import Path

# Files read by more than one group.
PYPROJECTS = [
    "pyproject.toml",
    "backend/pyproject.toml",
    "scraper/pyproject.toml",
    "shared/pyproject.toml",
]
PACKAGES = PYPROJECTS[1:]  # Not the root, which builds nothing.
DOCKERFILES = ["backend/Dockerfile", "scraper/Dockerfile"]
WORKFLOWS = sorted(str(path) for path in Path(".github/workflows").glob("*.yml"))


def find(file: str, regex: str) -> str:
    """Find the version on the one line of a file that a regex matches.

    Args:
        file: The file, from the repository's root.
        regex: A regex whose group is the version.

    Returns:
        The version.
    """
    matches = re.findall(regex, Path(file).read_text(), re.MULTILINE)

    # Exactly one line, so a line that moves or changes shape stops the check
    # instead of quietly dropping out of it.
    if len(matches) != 1:
        sys.exit(f"{file}: {regex} matches {len(matches)} lines, not one")

    return matches[0]


def agree(group: str, versions: dict[str, str]) -> bool:
    """Check that every file holds the same version, printing them if not.

    Args:
        group: What the versions are of, such as "Node".
        versions: Each file's version.

    Returns:
        Whether they agree.
    """
    if len(set(versions.values())) == 1:
        return True

    lines = [f"  {file}: {version}" for file, version in versions.items()]
    sys.stderr.write("\n".join([f"{group} versions disagree:", *lines, ""]))
    return False


def actions() -> dict[str, dict[str, str]]:
    """Find every GitHub Action's pin, in each workflow step that uses it.

    Returns:
        Each action's pins, by file and line, such as
        `{"actions/checkout": {".github/workflows/tests.yml:16": "3d3c… # v7.0.1"}}`.
    """
    pins: dict[str, dict[str, str]] = {}
    for file in WORKFLOWS:
        lines = Path(file).read_text().splitlines()
        for number, line in enumerate(lines, start=1):
            # The commit and its version comment, which must change together.
            match = re.search(r"uses: ([\w.-]+/[\w./-]+)@(\S+(?: # \S+)?)", line)
            if match:
                pins.setdefault(match[1], {})[f"{file}:{number}"] = match[2]
    return pins


# Each group's copies, read from their files. Python and uv only need the same
# major and minor version, so their regexes capture only that.
GROUPS = {
    # ISBNWatch's own version.
    "ISBNWatch": {file: find(file, r'^version = "(.+)"$') for file in PYPROJECTS},
    # The node image, and the version the workflows' setup-node reads.
    "Node": {
        ".node-version": find(".node-version", r"^(\S+)$"),
        "frontend/Dockerfile": find("frontend/Dockerfile", r"^FROM node:([\d.]+)-"),
    },
    # The python images, the version uv picks, and the version each project
    # requires.
    "Python": {
        ".python-version": find(".python-version", r"^(\d+\.\d+)"),
        **{file: find(file, r"^FROM python:(\d+\.\d+)") for file in DOCKERFILES},
        **{
            file: find(file, r'^requires-python = ">=(\d+\.\d+)"$')
            for file in PYPROJECTS
        },
    },
    # The uv images, and the uv_build each package builds with.
    "uv": {
        **{
            file: find(file, r"^FROM ghcr\.io/astral-sh/uv:(\d+\.\d+)")
            for file in DOCKERFILES
        },
        **{file: find(file, r'"uv_build~=(\d+\.\d+)') for file in PACKAGES},
    },
    # Each GitHub Action, pinned the same in every step that uses it.
    **actions(),
}

if __name__ == "__main__":
    # Check every group before exiting, so one run reports every mismatch.
    results = [agree(group, versions) for group, versions in GROUPS.items()]
    sys.exit(0 if all(results) else 1)
