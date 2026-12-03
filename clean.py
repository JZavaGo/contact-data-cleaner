import argparse
import sys

from cleaner.files import read_table, write_outputs
from cleaner.pipeline import clean_contacts
from cleaner.report import format_report


def main():
    parser = argparse.ArgumentParser(
        description="Clean and validate a contact list (CSV or Excel) for Honduran phone numbers and emails."
    )
    parser.add_argument("input", help="CSV or Excel file")
    parser.add_argument("-o", "--out", default="output", help="output folder (default: output)")
    parser.add_argument("--sheet", help="sheet name when the input is an Excel file")
    parser.add_argument("--excel", action="store_true", help="write the result as .xlsx even for CSV input")
    args = parser.parse_args()

    try:
        raw = read_table(args.input, args.sheet)
        clean, rejected, report = clean_contacts(raw)
    except (FileNotFoundError, ValueError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1

    paths = write_outputs(clean, rejected, report, args.input, args.out, as_excel=args.excel or None)
    print(format_report(report, args.input))
    for kind, path in paths.items():
        print(f"{kind:<9}{path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
