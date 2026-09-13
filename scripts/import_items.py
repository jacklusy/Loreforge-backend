"""
Import digital game items from a CSV file into the products table.

Usage (from the backend/ directory, with the venv active):
    python -m scripts.import_items [path/to/items.csv]

Defaults to data/items.csv. Safe to re-run: an existing product (matched by its CSV
`id`) is updated in place rather than duplicated, so importing the same file twice
leaves the table in the same state as importing it once.
"""
import csv
import sys
from decimal import Decimal, InvalidOperation
from pathlib import Path

from app.core.database import SessionLocal
from app.models.product import Location, Product

DEFAULT_CSV_PATH = Path(__file__).resolve().parent.parent / "data" / "items.csv"


def parse_row(row: dict[str, str]) -> dict:
    """Convert one raw CSV row into typed keyword arguments for a Product."""
    try:
        price = Decimal(row["price"])
    except (InvalidOperation, KeyError) as exc:
        raise ValueError(f"Invalid price in row {row!r}") from exc

    try:
        location = Location(row["location"].strip().upper())
    except ValueError as exc:
        raise ValueError(f"Invalid location in row {row!r}") from exc

    return {
        "id": int(row["id"]),
        "title": row["title"].strip(),
        "description": row["description"].strip(),
        "price": price,
        "location": location,
    }


def import_items(csv_path: Path) -> int:
    """Import every row of the CSV, inserting new products or updating existing ones."""
    imported = 0
    with SessionLocal() as db, csv_path.open(newline="", encoding="utf-8") as csv_file:
        for raw_row in csv.DictReader(csv_file):
            data = parse_row(raw_row)
            product = db.get(Product, data["id"])
            if product is None:
                db.add(Product(**data))
            else:
                for field, value in data.items():
                    setattr(product, field, value)
            imported += 1
        db.commit()
    return imported


if __name__ == "__main__":
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_CSV_PATH
    count = import_items(path)
    print(f"Imported {count} products from {path}")
