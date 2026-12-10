"""Generate a Perseus 3.0.1.0 session for MaxQuant LFQ proteinGroups.txt."""

import argparse
from collections import Counter
import csv
from pathlib import Path

from grouped_analysis import categorical_annotation, two_sample_tests, valid_values
from imputation_xml import CONSTANT, NORMAL, constant, normal_distribution
from session_xml import (
    Session, choice_branches, element, multi_choice, parameter, parameter_group,
    parameters, single_choice,
)


FLAGS = ("Only identified by site", "Reverse", "Potential contaminant")


def read_header(path):
    with path.open(encoding="utf-8-sig", newline="") as handle:
        header = next(csv.reader(handle, delimiter="\t", quoting=csv.QUOTE_NONE), [])
    if not header or any(not name for name in header) or len(header) != len(set(header)):
        raise ValueError("Expected a TSV header with nonempty, unique column names.")
    return header


def read_groups(path, samples):
    with path.open(encoding="utf-8-sig", newline="") as handle:
        rows = csv.reader(handle, delimiter="\t", quoting=csv.QUOTE_NONE)
        if next(rows, None) != ["column", "group"]:
            raise ValueError("Expected a sample map with the TSV header column<TAB>group.")
        groups = {}
        for row in rows:
            if len(row) != 2 or row[0] in groups:
                raise ValueError(f"Invalid or duplicate sample in sample-map row {rows.line_num}.")
            column, label = row
            groups[column] = label
    missing = set(samples) - groups.keys()
    extra = groups.keys() - set(samples)
    if missing or extra:
        raise ValueError(f"Sample map must match the selected columns. Missing {sorted(missing)}. Extra {sorted(extra)}.")
    return {sample: groups[sample] for sample in samples}


def count_flagged(path, header, flags):
    """Count matches still present when each successive MaxQuant flag is filtered."""
    indices = [header.index(flag) for flag in flags]
    counts = [0] * len(flags)
    retained = 0
    with path.open(encoding="utf-8-sig", newline="") as handle:
        rows = csv.reader(handle, delimiter="\t", quoting=csv.QUOTE_NONE)
        next(rows)
        for row in rows:
            if not row:
                continue
            if len(row) != len(header):
                raise ValueError(f"Row {rows.line_num} has {len(row)} fields. Expected {len(header)}.")
            values = [row[index] for index in indices]
            if any(value not in ("", "+") for value in values):
                raise ValueError(f"Row {rows.line_num} has a MaxQuant flag other than blank or '+'.")
            if "+" in values:
                counts[values.index("+")] += 1
            else:
                retained += 1
    if not retained:
        raise ValueError("No rows remain after removing MaxQuant-flagged rows.")
    return counts


def matrix_upload(path, header, samples, id_column, flags):
    params = parameters()
    group = parameter_group(params)
    column_index = {name: index for index, name in enumerate(header)}
    lines = [
        str(path), ";".join(header), ";".join(str(column_index[name]) for name in samples),
        "", ";".join(str(column_index[name]) for name in flags), str(column_index[id_column]), "", "False",
    ]
    if any(";" in name or "\r" in name or "\n" in name for name in header):
        raise ValueError("Perseus cannot serialize header names containing semicolons or line breaks.")
    if "\r" in str(path) or "\n" in str(path):
        raise ValueError("Input file path cannot contain line breaks.")
    file_param = parameter(group, "PerseusLoadMatrixParamWf", "File", "\n".join(lines), assembly="BaseLib")
    element(element(file_param, "MainFilterParameters"), "ArrayOfParameters")
    element(element(file_param, "NumericalFilterParameters"), "ArrayOfParameters")
    limit = parameter(group, "BoolWithSubParamsWf", "Limit rows", "false", assembly="BaseLib")
    element(element(limit, "SubParamsFalse"), "Parameters")
    limit_group = parameter_group(element(element(limit, "SubParamsTrue"), "Parameters"))
    parameter(limit_group, "IntParamWf", "Number of rows", 1000)
    return params


def exclude_flag(flags, index):
    params = parameters()
    group = parameter_group(params)
    branches = choice_branches(group, "Column", index, flags)
    for branch in branches:
        multi_choice(branch, "Values", [0], ["+"])
    single_choice(group, "Mode", 0, ["Remove matching rows", "Keep matching rows"])
    single_choice(group, "Filter mode", 0, ["Reduce matrix", "Add categorical column", "Split Matrix"])
    return params


def log2_transform(samples):
    params = parameters()
    group = parameter_group(params)
    parameter(group, "StringParamWf", "Transformation", "log2(x)")
    multi_choice(group, "Columns", range(len(samples)), samples)
    return params


def export_matrix(path):
    params = parameters()
    group = parameter_group(params)
    parameter(group, "FileParamWf", "File name", path, assembly="BaseLib")
    parameter(group, "BoolParamWf", "Write quality and imputed matrices", "false")
    parameter(group, "BoolParamWf", "Export with annotations", "true")
    return params


def build(args):
    source = args.input.resolve(strict=True)
    header = read_header(source)
    samples = args.sample or [name for name in header if name.startswith("LFQ intensity ")]
    if not samples or len(samples) != len(set(samples)) or set(samples) - set(header):
        raise ValueError("Supply unique expression-column names from the TSV header with --sample.")
    id_column = args.id_column or next(
        (name for name in ("Majority protein IDs", "Protein IDs") if name in header), None
    )
    if id_column not in header:
        raise ValueError("Protein identifier column missing. Supply its exact name with --id-column.")
    flags = [name for name in FLAGS if name in header]
    if {id_column, *flags}.intersection(samples) or id_column in flags:
        raise ValueError("Expression, ID and flag column selections must be disjoint.")
    session_path = args.session.resolve()
    if not session_path.name.endswith(".session.xml"):
        raise ValueError("Use the .session.xml suffix for the generated workflow.")
    if session_path == source:
        raise ValueError("The session must have a different path from the input matrix.")
    export_path = args.export.resolve() if args.export else None
    if export_path is not None:
        if export_path in (source, session_path) or export_path.exists():
            raise ValueError("Use a new export path distinct from the input matrix and session.")
        if not export_path.parent.is_dir():
            raise ValueError("The export directory does not exist.")

    session = Session()
    matrix = session.load("Generic matrix upload", matrix_upload(source, header, samples, id_column, flags))
    flag_counts = count_flagged(source, header, flags) if flags and not args.keep_flagged else []
    for index, count in enumerate(flag_counts):
        if count:
            matrix, = session.process(matrix, "Filter rows based on categorical column", exclude_flag(flags, index))
    if not args.already_log2:
        matrix, = session.process(matrix, "Transform", log2_transform(samples))

    if (args.compare or args.valid_mode != "total") and not args.groups:
        raise ValueError("Supply --groups for a contrast or a group-aware valid-value filter.")
    if args.valid_mode != "total" and args.min_valid is None:
        raise ValueError("Supply --min-valid when selecting a group-aware valid-value mode.")
    sample_groups = read_groups(args.groups, samples) if args.groups else {}
    if sample_groups:
        matrix, = session.process(matrix, "Categorical annotation rows", categorical_annotation(sample_groups))
    if args.min_valid is not None:
        group_sizes = Counter(sample_groups.values()).values()
        maximum = {
            "total": len(samples), "each-group": min(group_sizes, default=0),
            "any-group": max(group_sizes, default=0),
        }[args.valid_mode]
        if args.min_valid > maximum:
            raise ValueError(f"At most {maximum} observations can meet --valid-mode {args.valid_mode}.")
        matrix, = session.process(
            matrix, "Filter rows based on valid values", valid_values(args.min_valid, mode=args.valid_mode),
        )
    normal_options = (args.impute_width, args.impute_down_shift, args.impute_mode)
    if args.impute != "normal" and any(value is not None for value in normal_options):
        raise ValueError("Supply --impute normal with its width, down-shift or mode options.")
    if args.impute != "constant" and args.impute_value is not None:
        raise ValueError("Supply --impute constant with --impute-value.")
    if args.impute == "normal":
        width, down_shift, mode = (
            default if value is None else value for value, default in zip(normal_options, (0.3, 1.8, "per-column"))
        )
        matrix, = session.process(
            matrix, NORMAL, normal_distribution(samples, width=width, down_shift=down_shift, mode=mode),
        )
    elif args.impute == "constant":
        value = 0 if args.impute_value is None else args.impute_value
        matrix, = session.process(matrix, CONSTANT, constant(samples, value=value))
    if args.compare:
        matrix, _summary = session.process(
            matrix, "Two-sample tests",
            two_sample_tests(sample_groups, *args.compare, test=args.test, fdr=args.fdr),
            outputs=2,
        )
    if export_path is not None:
        session.export(matrix, "Generic matrix export", export_matrix(export_path))
    session.write(session_path)
    print(f"Wrote {session_path}")
    print(f"Expression columns ({len(samples)}): {', '.join(samples)}")
    for flag, count in zip(flags, flag_counts):
        print(f"{flag}: {count} rows to exclude at this step")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path, help="Input proteinGroups.txt TSV.")
    parser.add_argument("session", type=Path, help="New .session.xml path.")
    parser.add_argument("--export", type=Path, help="New TSV path to export during session execution.")
    parser.add_argument("--sample", action="append", help="Exact expression column, repeat to set analysis order.")
    parser.add_argument("--id-column", help="Exact protein identifier column.")
    parser.add_argument("--already-log2", action="store_true", help="Skip log2 for already transformed values.")
    parser.add_argument("--keep-flagged", action="store_true", help="Keep MaxQuant-flagged rows.")
    parser.add_argument("--groups", type=Path, help="TSV with columns 'column' and 'group', one row per sample.")
    parser.add_argument("--min-valid", type=int, help="Minimum number of observed values after log2.")
    parser.add_argument(
        "--valid-mode", choices=("total", "each-group", "any-group"), default="total",
        help="Scope of --min-valid (default: total).",
    )
    parser.add_argument("--impute", choices=("normal", "constant"), help="Optional imputation before testing.")
    parser.add_argument("--impute-width", type=float, help="Normal-distribution width multiplier (default: 0.3).")
    parser.add_argument("--impute-down-shift", type=float, help="Normal-distribution down shift (default: 1.8).")
    parser.add_argument("--impute-mode", choices=("per-column", "total"), help="Normal imputation scope (default: per-column).")
    parser.add_argument("--impute-value", type=float, help="Constant fill value (default: 0).")
    parser.add_argument("--compare", nargs=2, metavar=("TREATMENT", "CONTROL"), help="Two-sided, unpaired contrast.")
    parser.add_argument("--test", choices=("welch", "student"), default="welch", help="T-test (default: welch).")
    parser.add_argument("--fdr", type=float, default=0.05, help="Benjamini–Hochberg FDR threshold (default: 0.05).")
    args = parser.parse_args()
    try:
        build(args)
    except (OSError, ValueError, csv.Error) as exc:
        parser.exit(1, f"{exc}\n")


if __name__ == "__main__":
    main()
