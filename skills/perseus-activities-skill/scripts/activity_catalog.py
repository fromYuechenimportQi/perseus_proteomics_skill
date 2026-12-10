"""Search the installed-version activity index and print default parameter XML."""

import argparse
import json
from pathlib import Path
import sys
import xml.etree.ElementTree as ET


REFERENCES = Path(__file__).resolve().parents[1] / "references"
SEARCH_ALIASES = {
    ("Matrix", "Processing", "Transform"): (
        "log2 transformation", "log2(x)", "log2 转换", "对数转换",
    ),
}


def read_catalog():
    root = ET.parse(REFERENCES / "activity-defaults.xml").getroot()
    for activity in root.findall("Activity"):
        record = dict(activity.attrib, tab="Matrix", section="Processing")
        params = activity.find("Parameters")
        if params is not None:
            record["parameters_xml"] = ET.tostring(params, encoding="unicode").strip()
        record["diagnostic"] = activity.findtext("Diagnostic", "")
        yield record
    registry = json.loads((REFERENCES / "activity-registry.json").read_text(encoding="utf-8"))
    yield from registry["activities"]


def menu_path(activity):
    return " / ".join(
        activity[key] for key in ("tab", "section", "category", "heading", "name") if activity.get(key)
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("query", nargs="?", default="", help="Find a name, menu segment, node kind, type or alias.")
    parser.add_argument("--tab", choices=("Matrix", "Network"), help="Limit to one GUI tab.")
    parser.add_argument("--section", help="Limit to the named GUI ribbon section.")
    parser.add_argument("--parameters", metavar="NAME", help="Print XML for one exact activity name.")
    args = parser.parse_args()
    query = args.query.casefold()
    matches = []
    for activity in read_catalog():
        if args.tab and args.tab != activity["tab"]:
            continue
        if args.section and args.section.casefold() != activity["section"].casefold():
            continue
        identity = activity["tab"], activity["section"], activity["name"]
        aliases = SEARCH_ALIASES.get(identity, ())
        haystack = " ".join((menu_path(activity), activity["kind"], activity["type"], *aliases)).casefold()
        if query in haystack:
            matches.append(activity)
    matches.sort(key=menu_path)

    if args.parameters is not None:
        matches = [activity for activity in matches if activity["name"].casefold() == args.parameters.casefold()]
        if len(matches) != 1:
            options = "\n".join(menu_path(activity) for activity in matches)
            parser.exit(1, f"Expected one exact activity. Found {len(matches)}.\n{options}\n")
        (activity,) = matches
        xml = activity.get("parameters_xml")
        if xml is None:
            reason = activity.get("diagnostic") or activity.get("status", "no parameter snapshot")
            parser.exit(1, f"{menu_path(activity)}: {reason}\n")
        if activity.get("status") == "context-required" or activity.get("context") == "synthetic":
            print("Example parameters use a probe matrix. Rebind columns, groups and other inputs.", file=sys.stderr)
        if activity.get("diagnostic"):
            print(activity["diagnostic"], file=sys.stderr)
        print(xml)
        return

    if not matches:
        parser.exit(1, "No matching activities.\n")
    for activity in matches:
        status = activity.get("status", "listed")
        print(f"{menu_path(activity)}  [{activity['kind']}, {status}]")


if __name__ == "__main__":
    main()
