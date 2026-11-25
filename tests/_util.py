"""Shared helpers for the test suite. Standard library only: run with
`python3 -m unittest discover -s tests` (or pytest, if you prefer)."""

import contextlib
import io
import os
import shutil
import sys
import tempfile

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILL_NAME = "grants-inkind-support-il"
SKILL = os.path.join(REPO, "skills", SKILL_NAME)
SCRIPTS = os.path.join(SKILL, "scripts")
TOOLS = os.path.join(REPO, "tools")
KNOWLEDGE = os.path.join(REPO, "knowledge")
FIXTURES = os.path.join(REPO, "tests", "fixtures")
FIXTURE_KB = os.path.join(FIXTURES, "kb")
FEEDS = os.path.join(FIXTURES, "feeds")
KB_PY = os.path.join(SCRIPTS, "kb.py")

sys.dont_write_bytecode = True
for path in (SCRIPTS, TOOLS):
    if path not in sys.path:
        sys.path.insert(0, path)

EM_DASH = chr(0x2014)
EN_DASH = chr(0x2013)
RLM = chr(0x200F)
ZWSP = chr(0x200B)


def read(*parts):
    with open(os.path.join(REPO, *parts), "r", encoding="utf-8") as handle:
        return handle.read()


def run(module, argv):
    """Run a command line in-process. Returns (exit_code, stdout, stderr)."""
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        try:
            code = module.main(list(argv))
        except SystemExit as exc:
            code = exc.code
    return code, out.getvalue(), err.getvalue()


@contextlib.contextmanager
def kb_copy(source=FIXTURE_KB):
    """A throwaway copy of a knowledge base, for tests that tamper with it."""
    base = tempfile.mkdtemp(prefix="gik-kb-test-")
    target = os.path.join(base, "knowledge")
    shutil.copytree(source, target)
    try:
        yield target
    finally:
        shutil.rmtree(base, ignore_errors=True)


@contextlib.contextmanager
def temp_dir():
    base = tempfile.mkdtemp(prefix="gik-test-")
    try:
        yield base
    finally:
        shutil.rmtree(base, ignore_errors=True)


def edit(root, rel, old, new, count=1):
    """Replace text in one file of a copied knowledge base. Fails when the text is not there, so a test cannot pass by accident."""
    path = os.path.join(root, *rel.split("/"))
    with open(path, "r", encoding="utf-8") as handle:
        text = handle.read()
    assert old in text, "%s does not hold %r" % (rel, old)
    with open(path, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(text.replace(old, new, count))


TEXT_EXTENSIONS = (".py", ".md", ".json", ".yml", ".yaml", ".txt", ".sh", ".toml", ".cfg", ".cff", ".svg", ".csv")
TEXT_NAMES = ("LICENSE", "NOTICE", "CODEOWNERS", ".gitignore", ".gitattributes")


def text_files(root, extensions=TEXT_EXTENSIONS):
    """Every text file under root, skipping VCS, caches and build output."""
    skip = {".git", "__pycache__", ".pytest_cache", "node_modules", ".venv", "dist", ".watch"}
    for folder, dirs, files in os.walk(root):
        dirs[:] = [name for name in dirs if name not in skip]
        for name in files:
            if name.endswith(extensions) or name in TEXT_NAMES:
                yield os.path.join(folder, name)
