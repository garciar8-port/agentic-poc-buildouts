"""Install portable skills or build the checked-in Claude marketplace package."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parent / "skills"
PACKAGE = HERE / "claude" / "skills"
MARKER = ".apb-install.json"


def render(source, target, docs=None):
    header, body = source.read_text(encoding="utf-8").split("\n---\n", 1)
    files = {}
    if target in ("claude", "plugin"):
        header += "\ndisable-model-invocation: true"
    if target == "codex":
        files["agents/openai.yaml"] = "policy:\n  allow_implicit_invocation: false\n"
    if target == "plugin":
        docs = "${user_config.projects_dir}"
    if docs and "<docs-root>" in body:
        body = body.replace("then the configured docs parent",
                            f"then the configured docs parent ({json.dumps(docs, ensure_ascii=False)}, ignore if empty or unresolved)")
    files["SKILL.md"] = header + "\n---\n" + body
    return {key: value.encode("utf-8") for key, value in files.items()}


def contents(folder):
    if folder.is_symlink() or not folder.is_dir():
        raise ValueError(f"Expected a skill directory at {folder}")
    files = {}
    for path in folder.rglob("*"):
        if path.is_symlink():
            raise ValueError(f"Refusing symlink {path}")
        if path.is_file():
            files[str(path.relative_to(folder))] = path.read_bytes()
    return files


def digest(files):
    return {name: hashlib.sha256(data).hexdigest() for name, data in files.items()}


def write(folder, files):
    for name, data in files.items():
        path = folder / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["install", "uninstall", "build", "check"])
    parser.add_argument("--target", choices=["portable", "codex", "claude"])
    parser.add_argument("--skills-dir", type=Path)
    parser.add_argument("--projects-dir", type=Path)
    parser.add_argument("-y", "--yes", action="store_true", help="Skip removal confirmation")
    args = parser.parse_args()
    sources = {p.parent.name: p for p in sorted(SOURCE.glob("*/SKILL.md"))}
    if args.action in ("build", "check"):
        expected = {f"{name}/{file}": data for name, src in sources.items()
                    for file, data in render(src, "plugin").items()}
        if args.action == "build":
            write(PACKAGE, expected)
        if contents(PACKAGE) != expected:
            sys.exit("Plugin out of date. Run python3 adapters/manage.py build and remove stale files.")
        print("Claude adapter matches shared skills.")
        return

    target = args.target or "portable"
    root = args.skills_dir
    if root is None and args.target is None and os.getenv("CLAUDE_SKILLS_DIR"):
        root = Path(os.environ["CLAUDE_SKILLS_DIR"])
        target = "claude"
    if root is None:
        if target == "portable":
            parser.error("Choose --target codex, --target claude or --skills-dir PATH")
        root = Path.home() / (".agents" if target == "codex" else ".claude") / "skills"
    root = root.expanduser().resolve()
    docs = str(args.projects_dir.expanduser().resolve()) if args.projects_dir else None

    # Validate the entire destination before replacing or deleting anything.
    changes = []
    for name, source in sources.items():
        folder = root / name
        old = {}
        if folder.exists() or folder.is_symlink():
            old = contents(folder)
            marker = old.pop(MARKER, None)
            if marker is None or json.loads(marker) != digest(old):
                sys.exit(f"Unmanaged or modified skill at {folder}. Move it aside first.")
        elif args.action == "uninstall":
            continue
        new = {}
        if args.action == "install":
            new = render(source, target, docs)
            new[MARKER] = json.dumps(digest(new), sort_keys=True).encode()
        changes.append((folder, old, new))

    if not changes:
        print(f"No managed skills in {root}")
        return
    print(f"{args.action.capitalize()} in {root}: " + ", ".join(p.name for p, _, _ in changes))
    if args.action == "uninstall" and not args.yes:
        if input("Proceed? [y/N] ").lower() != "y":
            return
    for folder, old, new in changes:
        for name in old.keys() - new.keys():
            (folder / name).unlink()
        agents = folder / "agents"
        if agents.is_dir() and not any(agents.iterdir()):
            agents.rmdir()
        if new:
            write(folder, new)
        else:
            (folder / MARKER).unlink()
            if not any(folder.iterdir()):
                folder.rmdir()


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError) as error:
        sys.exit(str(error))
