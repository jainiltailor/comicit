"""Collect facts about a codebase, to keep a comic about it accurate.

Example:
    python scan_repo.py path/to/project

Prints JSON. It only reads files: nothing from the project is run, and nothing
is sent anywhere. Author names and the contents of secret files are left out.
"""

import argparse
import json
import os
import re
import subprocess
import sys
from collections import Counter
from pathlib import Path, PurePosixPath

LANGUAGES = {
    ".py": "Python", ".js": "JavaScript", ".jsx": "JavaScript", ".mjs": "JavaScript",
    ".cjs": "JavaScript", ".ts": "TypeScript", ".tsx": "TypeScript", ".java": "Java",
    ".kt": "Kotlin", ".scala": "Scala", ".go": "Go", ".rs": "Rust", ".c": "C",
    ".h": "C", ".cc": "C++", ".cpp": "C++", ".hpp": "C++", ".cs": "C#",
    ".rb": "Ruby", ".php": "PHP", ".swift": "Swift", ".dart": "Dart", ".lua": "Lua",
    ".r": "R", ".jl": "Julia", ".ex": "Elixir", ".exs": "Elixir", ".hs": "Haskell",
    ".clj": "Clojure", ".sh": "Shell", ".ps1": "PowerShell", ".sql": "SQL",
    ".html": "HTML", ".css": "CSS", ".scss": "CSS", ".vue": "Vue",
    ".svelte": "Svelte", ".ipynb": "Jupyter Notebook",
}
MARKUP = {"HTML", "CSS", "Jupyter Notebook"}
SKIPPED_FOLDERS = {
    ".git", ".hg", ".svn", ".idea", ".vscode", ".venv", "venv", "env", "node_modules",
    "bower_components", "vendor", "third_party", "dist", "build", "target", "out",
    "coverage", "__pycache__", ".next", ".nuxt", ".tox", ".gradle",
}
SKIPPED_FILES = re.compile(
    r"\.min\.(js|css)$|\.(lock|map)$|(^|/)(package-lock\.json|pnpm-lock\.yaml|go\.sum)$",
    re.IGNORECASE,
)
SECRET_FILES = re.compile(
    r"(^|/)(\.env(\..+)?|\.npmrc|\.netrc|\.pypirc|id_[a-z0-9]+|credentials(\..+)?"
    r"|secrets?(\..+)?)$|\.(pem|key|pfx|p12|keystore)$",
    re.IGNORECASE,
)
ENTRY_POINT = re.compile(
    r"(^|/)(__main__|main|index|app|cli|server|program|manage)\.\w+$", re.IGNORECASE
)
TEST_FILE = re.compile(
    r"(^|/)(tests?|specs?|__tests__)/|(^|/)test_[^/]+$|[._-](test|spec)\.\w+$",
    re.IGNORECASE,
)
MANIFESTS = {
    "package.json", "pyproject.toml", "setup.py", "setup.cfg", "requirements.txt",
    "cargo.toml", "go.mod", "pom.xml", "build.gradle", "build.gradle.kts", "gemfile",
    "composer.json", "pubspec.yaml", "dockerfile", "docker-compose.yml", "makefile",
    "cmakelists.txt", "skill.md",
}
MAX_FILE_SIZE = 1_000_000
MAX_FILES = 20_000
RECENT_COMMITS = 1000
LIST_LENGTH = 8


def _git(root, *arguments):
    """Run a read-only Git command, or return None if that does not work."""
    command = ["git", "-c", "core.fsmonitor=false", "-c", "log.showSignature=false",
               "-C", str(root), *arguments]
    try:
        result = subprocess.run(command, capture_output=True, timeout=60)
    except (OSError, subprocess.TimeoutExpired):
        return None
    if result.returncode:
        return None
    return result.stdout.decode("utf-8", "replace")


def _wanted(path):
    folders = PurePosixPath(path).parts[:-1]
    return not (
        any(folder.lower() in SKIPPED_FOLDERS for folder in folders)
        or SKIPPED_FILES.search(path) or SECRET_FILES.search(path)
    )


def list_files(root):
    """List project files with forward slashes, leaving out ignored ones."""
    listed = _git(root, "ls-files", "-z", "--cached", "--others", "--exclude-standard")
    paths = sorted(set(filter(None, (listed or "").split("\0"))))
    if not paths:  # Not a Git repository.
        for folder, folders, names in os.walk(root):
            folders[:] = sorted(f for f in folders if f.lower() not in SKIPPED_FOLDERS)
            inside = Path(folder).relative_to(root)
            paths.extend((inside / name).as_posix() for name in sorted(names))
            if len(paths) > MAX_FILES:
                break
    paths = [path for path in paths if _wanted(path)]
    return paths[:MAX_FILES], len(paths) > MAX_FILES


def _read(root, path):
    """Read a text file, or return None for links, big files and binary files."""
    file = root / path
    try:
        if file.is_symlink() or not file.is_file():
            return None
        if file.stat().st_size > MAX_FILE_SIZE:
            return None
        data = file.read_bytes()
    except OSError:
        return None
    return None if b"\0" in data else data.decode("utf-8-sig", "replace")


def _first_paragraph(markdown):
    """Find the sentence that says what a project is, below title and badges."""
    markdown = re.sub(r"<!--.*?-->", "", markdown, flags=re.DOTALL)
    markdown = re.sub(r"^(```|~~~).*?^\1", "", markdown, flags=re.DOTALL | re.MULTILINE)
    for block in re.split(r"\n\s*\n", markdown.replace("\r\n", "\n")):
        block = re.sub(r"^#.*\n?|^.*\n(=+|-+)[ ]*(\n|$)", "", block.strip())
        block = re.sub(r"!\[[^\]]*\](\([^)]*\)|\[[^\]]*\])", "", block)
        block = re.sub(r"\[([^\]]*)\](\([^)]*\)|\[[^\]]*\])", r"\1", block)
        block = " ".join(re.sub(r"<[^>]+>", "", block).split())
        if len(re.findall(r"\w+", block)) >= 4 and block[0] not in "|#":
            return block[:400]
    return None


def _descriptions(root, files, readme):
    """Collect what the project says about itself, by source."""
    found = {}
    if readme:
        found[readme] = _first_paragraph(_read(root, readme) or "")
    if "package.json" in files:
        try:
            package = json.loads(_read(root, "package.json") or "{}")
            if isinstance(package, dict):
                found["package.json"] = package.get("description")
        except ValueError:
            pass
    for name in ("pyproject.toml", "Cargo.toml"):
        if name in files:
            match = re.search(r'^description\s*=\s*"([^"\n]+)"', _read(root, name) or "",
                              re.MULTILINE)
            found[name] = match and match[1]
    return {name: value for name, value in found.items()
            if isinstance(value, str) and value.strip()}


def scan(root):
    """Return a dictionary of facts about the project in a folder."""
    root = Path(root).resolve()
    if not root.is_dir():
        raise ValueError(f"{root} is not a folder")
    files, cut_short = list_files(root)
    if not files:
        raise ValueError(f"{root} has no files to read")

    lines = {}
    for path in files:
        if PurePosixPath(path).suffix.lower() in LANGUAGES:
            contents = _read(root, path)
            if contents is not None:
                lines[path] = len(contents.splitlines())
    language = {path: LANGUAGES[PurePosixPath(path).suffix.lower()] for path in lines}
    languages = Counter()
    for path, count in lines.items():
        languages[language[path]] += count
    folders = Counter(path.split("/")[0] + "/" for path in files if "/" in path)
    tests = [path for path in files if TEST_FILE.search(path)]
    source = {path: count for path, count in lines.items()
              if path not in tests and language[path] not in MARKUP}
    readme = next((path for path in files
                   if re.fullmatch(r"readme(\.md|\.markdown)?", path, re.IGNORECASE)), None)

    history = _git(root, "log", f"-{RECENT_COMMITS}", "--no-merges", "--no-renames",
                   "--relative", "--name-only", "--format=", "-z", "--", ".")
    changes = Counter(path.strip("\n") for path in (history or "").split("\0"))
    known = set(source)
    busiest = [path for path, _ in changes.most_common() if path in known]

    def shortest_first(paths):
        return sorted(paths, key=lambda path: (path.count("/"), path))[:LIST_LENGTH]

    return {
        "name": root.name,
        "says_about_itself": _descriptions(root, files, readme),
        "readme": readme,
        "files": len(files),
        "file_list_cut_short": cut_short,
        "lines_by_language": dict(languages.most_common(LIST_LENGTH)),
        "files_by_folder": dict(folders.most_common(LIST_LENGTH)),
        "manifests": shortest_first(
            path for path in files if path.rsplit("/", 1)[-1].lower() in MANIFESTS),
        "entry_points": shortest_first(path for path in source if ENTRY_POINT.search(path)),
        "longest_source_files": sorted(source, key=lambda path: (-source[path], path))
                                [:LIST_LENGTH],
        "most_changed_source_files": busiest[:LIST_LENGTH],
        "test_files": len(tests),
    }


def main(arguments=None):
    parser = argparse.ArgumentParser(description="Print facts about a codebase as JSON.")
    parser.add_argument("folder", nargs="?", default=".", help="project folder")
    options = parser.parse_args(arguments)
    try:
        facts = scan(options.folder)
    except (OSError, ValueError) as error:
        print(f"error: {error}", file=sys.stderr)
        return 1
    print(json.dumps(facts, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
