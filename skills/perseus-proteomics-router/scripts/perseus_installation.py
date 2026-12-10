"""Register and retrieve this repository's Perseus 3.0.1 installation."""

import argparse
import json
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory


SKILL_DIR = Path(__file__).resolve().parents[1]
REPO_DIR = SKILL_DIR.parent.parent
CONFIG_DIR = REPO_DIR if (REPO_DIR / "scripts" / "install_skills.py").is_file() else SKILL_DIR
CONFIG = CONFIG_DIR / ".perseus" / "installation.json"
CLI_FILENAME = "PerseusCmd.dll"
SUPPORTED_VERSIONS = {"Perseus version 3.0.1", "Perseus version 3.0.1.0"}
SETUP_HINT = "Install Perseus 3.0.1 and .NET 8, or provide the directory of an existing installation."


def find_cli(path):
    directory = path.expanduser().resolve(strict=True)
    if directory.name.casefold() == "bin" and (directory / CLI_FILENAME).is_file():
        directory = directory.parent
    cli = directory / "bin" / CLI_FILENAME
    if not cli.is_file():
        raise ValueError(f"Expected bin/{CLI_FILENAME} in {directory}.")
    return directory, cli


def check_version(cli):
    try:
        completed = subprocess.run(
            ["dotnet", str(cli), "--version"],
            capture_output=True,
            text=True,
            errors="replace",
            timeout=20,
        )
    except FileNotFoundError as error:
        raise ValueError("The dotnet command is unavailable.") from error
    except subprocess.TimeoutExpired as error:
        raise ValueError("PerseusCmd --version timed out.") from error

    if completed.returncode != 0:
        detail = completed.stderr.strip().splitlines()
        message = f"PerseusCmd --version failed with exit code {completed.returncode}."
        raise ValueError(f"{message} {detail[0]}" if detail else message)

    lines = [line.strip() for line in completed.stdout.splitlines()]
    version = next((line for line in lines if line.startswith("Perseus version ")), None)
    if version not in SUPPORTED_VERSIONS:
        raise ValueError(f"Expected Perseus 3.0.1. Found {version or 'no recognized version'}.")


def load_directory():
    try:
        config = json.loads(CONFIG.read_text(encoding="utf-8"))
    except FileNotFoundError as error:
        raise ValueError("No Perseus installation has been saved for this skill bundle.") from error
    except ValueError as error:
        raise ValueError(f"Cannot read the Perseus installation setting in {CONFIG}.") from error

    name = config.get("installation_dir") if isinstance(config, dict) else None
    if not isinstance(name, str) or not Path(name).is_absolute():
        raise ValueError(f"Expected an absolute installation_dir in {CONFIG}.")
    return Path(name)


def save_directory(directory):
    CONFIG.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=CONFIG.parent) as workspace:
        staged = Path(workspace) / CONFIG.name
        content = json.dumps({"installation_dir": str(directory)}, indent=2) + "\n"
        staged.write_text(content, encoding="utf-8")
        staged.replace(CONFIG)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    register = commands.add_parser("set", help="Validate and save an installation directory.")
    register.add_argument("directory", type=Path)
    commands.add_parser("get", help="Print the validated path to PerseusCmd.dll.")
    args = parser.parse_args()

    try:
        selected = args.directory if args.command == "set" else load_directory()
        root, cli = find_cli(selected)
        check_version(cli)
        if args.command == "set":
            save_directory(root)
    except (OSError, RuntimeError, ValueError) as error:
        parser.exit(1, f"{error}\n{SETUP_HINT}\n")

    print(cli)


if __name__ == "__main__":
    main()
