"""Save private comic sources and recover a revision in a fresh sibling project."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import re
import shutil
import tempfile
from uuid import uuid4

FILES = {"book.json", "font.ttf", "approved.json", "profiles.json", "characters.json", "notes.md"}
TREES = {"art", "refs", "characters", "profiles"}
REVISION = r"[0-9]{8}T[0-9]{6}Z-[0-9a-f]{12}"


def regular(path):
    if path.is_symlink() or not path.is_file():
        raise ValueError(f"Expected a regular file: {path}")
    return path


def directory(path):
    if path.is_symlink() or not path.is_dir():
        raise ValueError(f"Expected a directory: {path}")
    return path


def walk(folder):
    for child in directory(folder).iterdir():
        if child.is_dir():
            yield from walk(child)
        else:
            yield regular(child)


def sources(root):
    regular(root / "book.json")
    for name in sorted(FILES):
        path = root / name
        if path.is_symlink() or path.exists():
            yield regular(path)
    for name in sorted(TREES):
        path = root / name
        if path.is_symlink() or path.exists():
            yield from walk(path)


def transfer(source, output=None):
    digest = hashlib.sha256()
    with regular(source).open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
            if output is not None:
                output.write(chunk)
    return digest.hexdigest()


def checked_parts(name):
    parts = name.split("/")
    if (any(part in ("", ".", "..") or "\\" in part or ":" in part for part in parts)
            or not (name in FILES or (len(parts) > 1 and parts[0] in TREES))):
        raise ValueError(f"Unsafe path in revision: {name}")
    return parts


def save(root, label):
    directory(root)
    paths = list(sources(root))
    for path in paths:
        checked_parts(path.relative_to(root).as_posix())
    history = root / ".history"
    objects = history / "objects"
    for folder in (history, objects):
        folder.mkdir(mode=0o700, exist_ok=True)
        directory(folder)
    revision = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ-") + uuid4().hex[:12]
    files = {}
    with tempfile.TemporaryDirectory(dir=history) as stage:
        temp = Path(stage) / "pending"
        for path in paths:
            with temp.open("wb") as stream:
                key = transfer(path, stream)
            blob = objects / key
            if blob.exists() or blob.is_symlink():
                if transfer(blob) != key:
                    raise ValueError("Damaged history object " + key)
            else:
                temp.rename(blob)
            files[path.relative_to(root).as_posix()] = key
        temp.write_text(json.dumps({"label": label, "files": files}), encoding="utf8")
        temp.rename(history / (revision + ".json"))
    return revision


def read(history, revision):
    if not re.fullmatch(REVISION, revision):
        raise ValueError("Use a revision ID from list")
    path = regular(history / (revision + ".json"))
    return json.loads(path.read_text(encoding="utf8"))


def restore(root, revision):
    history = directory(root / ".history")
    files = read(history, revision)["files"]
    objects = directory(history / "objects")
    if not isinstance(files, dict) or "book.json" not in files:
        raise ValueError("Missing book in revision")
    dest = Path(tempfile.mkdtemp(prefix=root.name + "-restored-", dir=root.parent))
    try:
        (dest / ".gitignore").write_text("*\n")
        for folder in ("art", "refs", "prompts"):
            (dest / folder).mkdir()
        for name, key in files.items():
            parts = checked_parts(name)
            if not re.fullmatch("[0-9a-f]{64}", key):
                raise ValueError("Unsafe path or object ID in revision")
            path = dest.joinpath(*parts)
            path.parent.mkdir(parents=True, exist_ok=True)
            with path.open("xb") as stream:
                if transfer(objects / key, stream) != key:
                    raise ValueError(f"Damaged revision file: {name}")
    except BaseException:
        shutil.rmtree(dest)
        raise
    return dest


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    for name in ("save", "list", "restore"):
        command = commands.add_parser(name)
        command.add_argument("project", type=Path)
        if name == "save":
            command.add_argument("--label", default="")
        elif name == "restore":
            command.add_argument("revision")
    args = parser.parse_args()
    root = args.project.resolve()
    try:
        if args.command == "save":
            print(save(root, args.label))
        elif args.command == "restore":
            print(restore(root, args.revision))
        else:
            history = directory(root) / ".history"
            if history.exists():
                for path in sorted(directory(history).glob("*.json")):
                    print(path.stem, json.dumps(read(history, path.stem)["label"]))
    except (ValueError, KeyError, OSError, TypeError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
