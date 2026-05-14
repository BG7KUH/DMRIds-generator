#!/usr/bin/env python3
"""Convert user.csv into DMRIds-select.dat format.

Input CSV columns:
RADIO_ID,CALLSIGN,FIRST_NAME,LAST_NAME,CITY,STATE,COUNTRY

Output DAT columns:
RADIO_ID<TAB>CALLSIGN<TAB>FIRST_NAME LAST_NAME<TAB>COUNTRY_CODE

Records are filtered by country code. By default the script keeps HK, CN, MO,
and MY, and you can extend the list with ``--countries``.
"""

from __future__ import annotations

import argparse
import csv
import sys
from pathlib import Path
from typing import Iterable, Optional

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from convert_user_csv import country_to_code, make_display_name


DEFAULT_COUNTRIES = {"HK", "CN", "MO", "MY"}


def parse_country_codes(raw_value: str) -> set[str]:
    if not raw_value.strip():
        return set()

    codes: set[str] = set()
    for item in raw_value.split(","):
        token = item.strip()
        if not token:
            continue
        if len(token) == 2 and token.isalpha():
            codes.add(token.upper())
        else:
            codes.add(country_to_code(token))
    return codes


def convert_csv(input_path: Path, output_path: Path, allowed_countries: Iterable[str]) -> int:
    allowed = {code.upper() for code in allowed_countries}

    with input_path.open("r", encoding="utf-8-sig", newline="") as source, output_path.open(
        "w", encoding="utf-8", newline=""
    ) as target:
        reader = csv.DictReader(source)
        required_columns = {"RADIO_ID", "CALLSIGN", "FIRST_NAME", "LAST_NAME", "COUNTRY"}
        missing_columns = required_columns.difference(reader.fieldnames or [])
        if missing_columns:
            missing_list = ", ".join(sorted(missing_columns))
            raise ValueError(f"Missing required CSV columns: {missing_list}")

        line_count = 0
        for row in reader:
            radio_id = (row.get("RADIO_ID") or "").strip()
            callsign = (row.get("CALLSIGN") or "").strip()
            if not radio_id or not callsign:
                continue

            country_code = country_to_code(row.get("COUNTRY", ""))
            if allowed and country_code.upper() not in allowed:
                continue

            display_name = make_display_name(row.get("FIRST_NAME", ""), row.get("LAST_NAME", ""))
            target.write(f"{radio_id}\t{callsign}\t{display_name}\t{country_code}\n")
            line_count += 1

    return line_count


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Convert user.csv into DMRIds-select.dat format")
    parser.add_argument(
        "input",
        nargs="?",
        default="user.csv",
        help="Source CSV file path (default: user.csv)",
    )
    parser.add_argument(
        "-o",
        "--output",
        default="DMRIds-select.dat",
        help="Destination DAT file path (default: DMRIds-select.dat)",
    )
    parser.add_argument(
        "--countries",
        default="HK,CN,MO,MY",
        help="Comma-separated country codes or country names to keep (default: HK,CN,MO,MY)",
    )
    return parser


def main(argv: Optional[list[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    input_path = Path(args.input)
    output_path = Path(args.output)
    allowed_countries = parse_country_codes(args.countries)

    converted = convert_csv(input_path, output_path, allowed_countries)
    if allowed_countries:
        allowed_text = ",".join(sorted(allowed_countries))
        print(f"Wrote {converted} records to {output_path} for countries: {allowed_text}")
    else:
        print(f"Wrote {converted} records to {output_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())