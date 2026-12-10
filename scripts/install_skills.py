"""Install or verify the complete Perseus skill bundle from a local checkout."""

import argparse
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import shutil
from tempfile import TemporaryDirectory


SOURCE = Path(__file__).resolve().parents[1] / "skills"
RECEIPT = ".perseus-install.json"
AGENT_DIRS = {"codex": ".agents", "claude-code": ".claude"}
PRIVATE_DIRS = {
    "perseus-customize-workflow": Path("assets/workflows"),
    "perseus-proteomics-router": Path(".perseus"),
}


def installed_names():
    names = []
    for entry in sorted(SOURCE.glob("*/SKILL.md")):
        name = entry.parent.name
        _, metadata, _ = entry.read_text(encoding="utf-8").split("---", 2)
        if not re.search(rf"(?m)^name: {re.escape(name)}\s*$", metadata):
            raise ValueError(f"The skill name does not match its directory in {entry}.")
        names.append(name)
    if not names:
        raise ValueError(f"No skills found in {SOURCE}.")
    return names


def is_link(path):
    return path.is_symlink() or getattr(path, "is_junction", lambda: False)()


def public_files(directory, name):
    if is_link(directory):
        raise ValueError(f"Expected a regular skill directory at {directory}.")
    if not directory.exists():
        return {}
    if not directory.is_dir():
        raise ValueError(f"Expected a skill directory at {directory}.")

    files = {}
    for current, folders, filenames in os.walk(directory):
        current = Path(current)
        relative_dir = current.relative_to(directory)
        folders[:] = [
            folder for folder in folders
            if folder != "__pycache__" and relative_dir / folder != PRIVATE_DIRS.get(name)
        ]
        for folder in folders:
            if is_link(current / folder):
                raise ValueError(f"Unexpected linked directory in the skill at {current / folder}.")
        for filename in filenames:
            relative = relative_dir / filename
            if relative == Path(RECEIPT) or relative == PRIVATE_DIRS.get(name) or relative.suffix in {".pyc", ".pyo"}:
                continue
            path = current / filename
            if is_link(path) or not path.is_file():
                raise ValueError(f"Expected a regular skill file at {path}.")
            files[relative.as_posix()] = sha256(path.read_bytes()).hexdigest()
    return files


def check_install(destination, expected):
    valid = True
    for name, files in expected.items():
        installed = public_files(destination / name, name)
        misses = sorted(set(files) - set(installed))
        extras = sorted(set(installed) - set(files))
        changed = sorted(path for path in files.keys() & installed.keys() if files[path] != installed[path])
        if misses or extras or changed:
            valid = False
            print(f"{name}: {len(misses)} missing, {len(changed)} changed, {len(extras)} extra")
        else:
            print(f"{name}: verified")
    return valid


def plan_install(destination, expected):
    plan = {}
    for name, files in expected.items():
        target = destination / name
        installed = public_files(target, name)
        receipt = target / RECEIPT
        if is_link(receipt):
            raise ValueError(f"Unexpected linked installation record at {receipt}.")
        if installed != files and target.exists():
            if not receipt.is_file():
                raise ValueError(f"An existing skill conflicts with {target}. Choose another destination.")
            previous = json.loads(receipt.read_text(encoding="utf-8"))
            if not isinstance(previous, dict) or any(previous.get(path) != digest for path, digest in installed.items()):
                raise ValueError(f"Installed files in {target} were edited. Review them before updating.")
        plan[name] = installed
    return plan


def install(destination, expected):
    plan = plan_install(destination, expected)
    destination.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(prefix=".perseus-stage-", dir=destination) as directory:
        staged = Path(directory)
        changes = []
        for name, files in expected.items():
            old = plan[name]
            changes.extend((destination / name / relative, None, old[relative]) for relative in old.keys() - files.keys())
            for relative, digest in files.items():
                if old.get(relative) != digest:
                    new = staged / "new" / name / relative
                    new.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copy2(SOURCE / name / relative, new)
                    if sha256(new.read_bytes()).hexdigest() != digest:
                        raise ValueError(f"Source file changed during installation at {SOURCE / name / relative}.")
                    changes.append((destination / name / relative, new, old.get(relative)))
            receipt = staged / "new" / name / RECEIPT
            receipt.parent.mkdir(parents=True, exist_ok=True)
            receipt.write_bytes((json.dumps(files, sort_keys=True, indent=2) + "\n").encode("utf-8"))
            installed_receipt = destination / name / RECEIPT
            old_receipt = sha256(installed_receipt.read_bytes()).hexdigest() if installed_receipt.is_file() else None
            changes.append((installed_receipt, receipt, old_receipt))

        applied = []
        try:
            for index, (target, new, expected_old) in enumerate(changes):
                if not target.resolve().is_relative_to(destination) or is_link(target):
                    raise ValueError(f"Installation path points outside the skill directory at {target}.")
                current = sha256(target.read_bytes()).hexdigest() if target.exists() else None
                if current != expected_old:
                    raise ValueError(f"Destination changed during installation at {target}.")
                if target.exists():
                    backup = staged / f"backup-{index}"
                    shutil.copy2(target, backup)
                else:
                    backup = None
                if new is None:
                    target.unlink()
                else:
                    target.parent.mkdir(parents=True, exist_ok=True)
                    new.replace(target)
                applied.append((target, backup))
            if not check_install(destination, expected):
                raise ValueError("Installed files did not match their source.")
        except (KeyboardInterrupt, OSError, ValueError):
            for target, backup in reversed(applied):
                if backup is None:
                    target.unlink(missing_ok=True)
                else:
                    backup.replace(target)
            raise


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--agent", choices=AGENT_DIRS, default="codex")
    scope = parser.add_mutually_exclusive_group()
    scope.add_argument("--global", dest="user_scope", action="store_true", help="Install for the current user.")
    scope.add_argument("--dest", type=Path, help="Use a different local skills directory.")
    action = parser.add_mutually_exclusive_group()
    action.add_argument("--list", action="store_true", help="List the available skills.")
    action.add_argument("--check", action="store_true", help="Verify the installed files.")
    args = parser.parse_args()

    try:
        names = installed_names()
        if args.list:
            print("\n".join(names))
            return 0
        base = Path.home() if args.user_scope else Path.cwd()
        destination = (args.dest or base / AGENT_DIRS[args.agent] / "skills").expanduser().resolve()
        if args.dest is None and not destination.is_relative_to(base.resolve()):
            raise ValueError("A linked skills directory leaves the requested scope. Use --dest to select it explicitly.")
        if destination == SOURCE or SOURCE in destination.parents:
            raise ValueError("Choose an installation directory outside the source skills directory.")
        expected = {name: public_files(SOURCE / name, name) for name in names}
        print(f"Skills directory: {destination}")
        if args.check:
            return int(not check_install(destination, expected))
        install(destination, expected)
    except (OSError, ValueError, RuntimeError) as error:
        parser.exit(1, f"{error}\n")
    except KeyboardInterrupt:
        parser.exit(130, "Installation interrupted.\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
