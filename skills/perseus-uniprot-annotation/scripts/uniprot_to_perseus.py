"""Convert a UniProtKB TSV export to a Perseus annotation .txt file."""

import argparse
import csv
import gzip
import re
from pathlib import Path


UNIPROT_HEADERS = (
    "Entry",
    "Gene Names (primary)",
    "Gene Names (ordered locus)",
    "Gene Ontology (biological process)",
    "Gene Ontology (molecular function)",
    "Gene Ontology (cellular component)",
    "Gene Ontology IDs",
)
PERSEUS_HEADERS = (
    "UniProt", "Gene name", "Ordered locus", "GOBP name", "GOMF name", "GOCC name", "GO IDs",
)
PERSEUS_TYPES = ("#!{Type}", "Text", "Text", "Categorical", "Categorical", "Categorical", "Categorical")


def join_values(value, separator=";"):
    """Trim and deduplicate items in order, preserving spaces within GO terms."""
    return ";".join(dict.fromkeys(item.strip() for item in value.split(separator) if item.strip()))


def convert(source, destination):
    if destination.suffix.lower() != ".txt":
        raise ValueError("Use a .txt destination for the Perseus annotation file.")
    opener = gzip.open if source.suffix.lower() == ".gz" else open
    created = False
    try:
        with opener(source, "rt", encoding="utf-8-sig", newline="") as input_file:
            rows = csv.reader(input_file, delimiter="\t", strict=True)
            header = next(rows, [])
            missing = [name for name in UNIPROT_HEADERS if name not in header]
            if missing:
                raise ValueError("Missing UniProtKB fields: " + ", ".join(missing))
            if len(header) != len(set(header)):
                raise ValueError("The UniProtKB TSV contains duplicate column names.")
            positions = [header.index(name) for name in UNIPROT_HEADERS]
            accessions = set()
            with destination.open("x", encoding="utf-8", newline="") as output_file:
                created = True
                writer = csv.writer(
                    output_file, delimiter="\t", lineterminator="\n", quoting=csv.QUOTE_NONE, quotechar=None,
                )
                writer.writerow(PERSEUS_HEADERS)
                writer.writerow(PERSEUS_TYPES)
                for row in rows:
                    if not row:
                        continue
                    if len(row) != len(header):
                        raise ValueError(f"Incorrect field count on TSV line {rows.line_num}.")
                    accession, gene, locus, bp, mf, cc, ids = (row[i] for i in positions)
                    accession = accession.strip()
                    if not re.fullmatch(r"[A-Za-z0-9]+(?:-[0-9]+)?", accession):
                        raise ValueError(f"Invalid accession on TSV line {rows.line_num}: {accession!r}.")
                    if accession in accessions:
                        raise ValueError(f"Duplicate accession on TSV line {rows.line_num}: {accession}.")
                    accessions.add(accession)
                    writer.writerow((
                        accession,
                        join_values(gene.replace(" ", ";")),
                        join_values(locus.replace(" ", ";")),
                        join_values(bp), join_values(mf), join_values(cc), join_values(ids),
                    ))
                if not accessions:
                    raise ValueError("The UniProtKB TSV contains no entries.")
                return len(accessions)
    except (OSError, EOFError, ValueError, csv.Error):
        if created:
            destination.unlink()
        raise


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help="UniProtKB export (.tsv or .tsv.gz).")
    parser.add_argument("destination", type=Path, help="New Perseus annotation .txt file.")
    args = parser.parse_args()
    try:
        count = convert(args.source, args.destination)
    except (OSError, EOFError, ValueError, csv.Error) as exc:
        parser.exit(1, f"{exc}\n")
    print(f"Wrote {count} UniProt accessions to {args.destination}")


if __name__ == "__main__":
    main()
