"""Save user-provided Perseus sessions and list the repository's local library."""

import argparse
import json
from pathlib import Path
import re
from tempfile import TemporaryDirectory

from session_summary import summarize_session


LIBRARY = Path(__file__).resolve().parents[1] / "assets" / "workflows"
SESSION_SUFFIX = ".session.xml"
SUMMARY_NAME = "summary.md"


def entry_details(directory, session):
    return {
        "id": directory.name,
        "filename": session.name,
        "xml": str(session),
        "summary": str(directory / SUMMARY_NAME),
    }


def saved_session(directory):
    if not directory.is_dir() or directory.is_symlink() or not (directory / SUMMARY_NAME).is_file():
        return None
    sessions = [
        path for path in directory.iterdir()
        if path.is_file() and not path.is_symlink() and path.name.casefold().endswith(SESSION_SUFFIX)
    ]
    if len(sessions) == 1:
        return sessions[0]
    return None


def list_sessions(library):
    if not library.exists():
        return []
    entries = []
    for directory in sorted(library.iterdir(), key=lambda path: path.name.casefold()):
        if directory.name.startswith("wf-"):
            session = saved_session(directory)
            if session is not None:
                entries.append(entry_details(directory, session))
    return entries


def import_session(source, library):
    if not source.name.casefold().endswith(SESSION_SUFFIX):
        raise ValueError("Choose a file ending in .session.xml.")
    content = source.read_bytes()
    summary = summarize_session(content, source.name)

    name = source.name[:-len(SESSION_SUFFIX)]
    slug = re.sub(r"[^\w-]+", "-", name.casefold()).strip("-_")[:48].rstrip("-_")
    identifier = "wf-" + (slug or "session")
    library.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(prefix=".incoming-", dir=library) as temporary:
        ready = Path(temporary) / "entry"
        ready.mkdir()
        (ready / source.name).write_bytes(content)
        (ready / SUMMARY_NAME).write_bytes(summary.encode("utf-8"))

        number = 1
        while True:
            destination = library / (identifier if number == 1 else f"{identifier}-{number}")
            if not destination.exists() and not destination.is_symlink():
                try:
                    ready.rename(destination)
                except OSError:
                    if not destination.exists() and not destination.is_symlink():
                        raise
                else:
                    return {**entry_details(destination, destination / source.name), "status": "added"}

            existing = saved_session(destination)
            if existing is not None and existing.name.casefold() == source.name.casefold():
                if existing.read_bytes() == content:
                    return {**entry_details(destination, existing), "status": "existing"}
            number += 1


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    importer = commands.add_parser("import", help="Store one or more .session.xml files and write summaries.")
    importer.add_argument("files", nargs="+", type=Path)
    commands.add_parser("list", help="List the custom sessions saved in this repository.")
    args = parser.parse_args()

    if args.command == "list":
        try:
            print(json.dumps(list_sessions(LIBRARY), indent=2))
        except OSError as exc:
            parser.exit(1, f"Could not read the workflow library: {exc}\n")
        return 0

    entries, errors = [], []
    for source in args.files:
        try:
            entries.append(import_session(source.expanduser(), LIBRARY))
        except (OSError, ValueError) as exc:
            errors.append({"source": str(source), "error": str(exc)})
    print(json.dumps({"entries": entries, "errors": errors}, indent=2))
    return int(bool(errors))


if __name__ == "__main__":
    raise SystemExit(main())
