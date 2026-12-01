"""Safe CSV and JSON storage helpers."""
import csv, json
from pathlib import Path

FIELDS = ["id", "date", "text", "sentiment", "score", "confidence"]

def ensure_data_files(csv_path: Path, json_path: Path):
    csv_path.parent.mkdir(parents=True, exist_ok=True)
    json_path.parent.mkdir(parents=True, exist_ok=True)
    if not csv_path.exists():
        with csv_path.open("w", newline="", encoding="utf-8") as f:
            csv.DictWriter(f, fieldnames=FIELDS).writeheader()
    if not json_path.exists():
        json_path.write_text("[]", encoding="utf-8")

def load_reviews(csv_path: Path):
    ensure_data_files(csv_path, csv_path.with_suffix(".json"))
    try:
        with csv_path.open("r", newline="", encoding="utf-8") as f:
            rows = list(csv.DictReader(f))
        for row in rows:
            for key in ("score", "confidence"):
                try: row[key] = float(row.get(key, 0))
                except (TypeError, ValueError): row[key] = 0
        return rows
    except (OSError, csv.Error, UnicodeDecodeError):
        return []

def save_review(record: dict, csv_path: Path, json_path: Path):
    ensure_data_files(csv_path, json_path)
    existing = load_reviews(csv_path)
    if any(str(r.get("id")) == str(record.get("id")) for r in existing):
        raise ValueError("A review with this ID already exists.")
    with csv_path.open("a", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS)
        writer.writerow({key: record.get(key, "") for key in FIELDS})
    try:
        data = json.loads(json_path.read_text(encoding="utf-8"))
        if not isinstance(data, list): data = []
    except (OSError, json.JSONDecodeError):
        data = []
    data.append(record)
    json_path.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")

def export_json(records, json_path: Path):
    json_path.parent.mkdir(parents=True, exist_ok=True)
    json_path.write_text(json.dumps(records, indent=2, ensure_ascii=False), encoding="utf-8")
