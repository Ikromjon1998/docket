"""Command line for Docket: python -m docket.cli ingest <folder>."""

import argparse
from pathlib import Path

from docket.ingest import ingest_folder


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(prog="docket")
    commands = parser.add_subparsers(dest="command", required=True)
    ingest = commands.add_parser("ingest", help="read a folder into chunks")
    ingest.add_argument("folder", type=Path)
    args = parser.parse_args(argv)

    if args.command == "ingest":
        chunks = ingest_folder(args.folder)
        chunk_set = sorted({chunk.file.name for chunk in chunks})
        print(f"{len(chunk_set)} files -> {len(chunks)} chunks")


if __name__ == "__main__":
    main()
