import argparse
import sys
import zipfile
from typing import Iterable, Optional

from remarkable_multidownload.api import (
    collect_file_ids,
    download_document_as_pdf,
    find_id_by_path,
)
from tqdm import tqdm


def _parse_args(argv: Optional[Iterable[str]] = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        prog="remarkable_multidownload",
        description=(
            "Download multiple files from your reMarkable tablet and save them into a ZIP file."
        ),
    )
    parser.add_argument(
        "--output",
        "-o",
        default="remarkable.zip",
        help="Output ZIP filename (default: remarkable.zip)",
    )
    parser.add_argument(
        "--path",
        "-p",
        default=None,
        help=(
            "Optional directory path on the reMarkable to download from (e.g. 'Notes/Project')."
        ),
    )
    return parser.parse_args(list(argv) if argv is not None else None)


def main(argv: Optional[Iterable[str]] = None) -> int:
    """CLI entry point.

    - Parses arguments (--output, --path)
    - Walks the document tree (optionally from --path)
    - Downloads PDFs while showing a tqdm progress bar with the current filename
    - Writes all files into the ZIP archive
    """
    try:
        args = _parse_args(argv)

        parent = find_id_by_path(args.path) if args.path else None
        ids = collect_file_ids(parent)

        items = list(ids.items())
        # Disable progress bar if not running in an interactive terminal
        disable_pb = not sys.stderr.isatty()
        with zipfile.ZipFile(args.output, "w", zipfile.ZIP_DEFLATED) as zip_file:
            with tqdm(total=len(items), unit="file", disable=disable_pb) as pbar:
                for file_path, file_id in items:
                    pbar.set_description(f"Downloading {file_path}")
                    pdf_content = download_document_as_pdf(file_id)
                    zip_file.writestr(file_path, pdf_content.getvalue())
                    pbar.update(1)
        print(f"Saved {len(items)} files to {args.output}")
        return 0
    except KeyboardInterrupt:
        return 130  # Ctrl+C
    except Exception as exc:  # pragma: no cover - surfaced as exit code in CLI
        print(f"Error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
