#!/usr/bin/env python3
"""
Transfer top-k sensitivity metrics from two sheets of
original_excel/RAG实验数据记录.xlsx into original_data/impact_of_topk.md.

Sheets used:
    - deepseek3.2 实验数据（global）(变化K)  -> K=5, K=20
    - deepseek3.2 实验数据（global）          -> K=10 (baseline)

Outputs 3 VikingRAG variants × 2 datasets (FinanceBench, VersionRAG)
across topk = 5, 10, 20. Missing values are filled with 0.

Dependencies:
    pip install python-calamine
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

try:
    from python_calamine import CalamineWorkbook
except ImportError as exc:  # pragma: no cover
    raise ImportError(
        "python-calamine is required. Install it with:\n"
        "    pip install python-calamine"
    ) from exc

# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------
ROOT = Path(__file__).resolve().parents[1]
EXCEL_PATH = ROOT / "original_excel" / "RAG实验数据记录.xlsx"
OUTPUT_PATH = ROOT / "original_data" / "impact_of_topk.md"

TARGET_DATASETS = [
    ("VersionRAG", "VersionRAG"),
]

METHOD_NAME_MAP = {
    "ov bot token极致精简版（无reference边的功能）": "vikingrag",
    "ov bot token极致精简版 - reference边learned版本": "vikingrag-r",
    "ov bot token极致精简版- reference边 learned；基于条件判断是否agentic": "vikingrag-rc",
}

# sheet_name -> (column_indices, parameter_extractor_or_fixed_value)
SHEETS = [
    # K=5 and K=20 from the sensitivity sheet
    (
        "deepseek3.2 实验数据（global）(变化K)",
        {"dataset": 3, "accuracy": 6, "time": 7, "token": 8},
        "extract",
    ),
    # K=10 baseline from the main global sheet
    (
        "deepseek3.2 实验数据（global）",
        {"dataset": 3, "accuracy": 7, "time": 8, "token": 9},
        10,
    ),
]

PARAM_VALUES = [1, 5, 10, 20, 100]


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------
def normalize_dataset(name: str) -> str:
    return re.sub(r"\s+", "", name.strip()).lower()


TARGET_DATASET_MAP = {
    normalize_dataset(excel_name): output_name
    for excel_name, output_name in TARGET_DATASETS
}


def parse_number(value):
    """Extract a numeric value from an Excel cell; return float/int or 0."""
    if value is None:
        return 0
    if isinstance(value, bool):
        return 0
    if isinstance(value, (int, float)):
        return value

    s = str(value).strip()
    if not s:
        return 0

    if "=" in s:
        s = s.split("=")[-1].strip()

    m = re.match(r"^([+-]?\d+(?:\.\d+)?)", s.replace(",", ""))
    if m:
        s = m.group(1)
    else:
        s = re.sub(r"(?<=\d)\s*[a-zA-Z]+$", "", s)
        s = s.replace(",", "").replace(" ", "")

    if not s or s.startswith(">") or s.startswith("<"):
        return 0

    try:
        f = float(s)
        if f.is_integer():
            return int(f)
        return f
    except ValueError:
        return 0


def extract_topk(note: str) -> int | None:
    """Parse K value from a note like 'K=5；草稿名字：VikingRAG'."""
    if not note:
        return None
    m = re.search(r"K\s*=\s*(\d+)", str(note))
    return int(m.group(1)) if m else None


def fmt_accuracy(value) -> str:
    num = parse_number(value)
    if num == 0:
        return "0"
    text = f"{num:.4f}"
    text = text.rstrip("0").rstrip(".")
    return text


def fmt_token(value) -> str:
    num = parse_number(value)
    return f"{int(round(num)):d}"


def fmt_time(value) -> str:
    num = parse_number(value)
    if num == 0:
        return "0"
    return f"{num:.2f}"


def read_blocks(rows: list[list]):
    """Split rows into per-method blocks."""
    blocks: list[tuple[str, list[list]]] = []
    current_name: str | None = None
    current_rows: list[list] = []

    def is_header_row(row: list) -> bool:
        first = (row[0] or "").strip() if row else ""
        return bool(first and first != "哪个大模型API？")

    def is_empty_row(row: list) -> bool:
        return all((cell is None or str(cell).strip() == "") for cell in row)

    for row in rows:
        if not row or is_empty_row(row):
            if current_name is not None:
                blocks.append((current_name, current_rows))
                current_name = None
                current_rows = []
            continue

        if is_header_row(row):
            if current_name is not None:
                blocks.append((current_name, current_rows))
            current_name = row[0].strip()
            current_rows = []
        else:
            if current_name is not None:
                current_rows.append(row)

    if current_name is not None:
        blocks.append((current_name, current_rows))

    return blocks


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------
def main() -> int:
    if not EXCEL_PATH.exists():
        print(f"Excel file not found: {EXCEL_PATH}", file=sys.stderr)
        return 1

    wb = CalamineWorkbook.from_path(str(EXCEL_PATH))

    # data[method][topk][dataset] -> metrics
    data: dict[str, dict[int, dict[str, dict[str, str]]]] = {
        method: {
            k: {ds_out: {"accuracy": "0", "token": "0", "time": "0"} for _, ds_out in TARGET_DATASETS}
            for k in PARAM_VALUES
        }
        for method in METHOD_NAME_MAP.values()
    }

    warnings: list[str] = []

    for sheet_name, cols, param_source in SHEETS:
        if sheet_name not in wb.sheet_names:
            warnings.append(f"Sheet not found: {sheet_name}")
            continue

        ws = wb.get_sheet_by_name(sheet_name)
        rows = ws.to_python()
        blocks = read_blocks(rows)

        for excel_name, data_rows in blocks:
            method_name = METHOD_NAME_MAP.get(excel_name)
            if method_name is None:
                continue  # ignore other methods (e.g., deepread in global sheet)

            # Determine parameter value.
            if param_source == "extract":
                # Parse K from the note in the first data row (column C).
                note = ""
                if data_rows:
                    note = (data_rows[0][2] or "") if len(data_rows[0]) > 2 else ""
                k = extract_topk(note)
                if k is None:
                    warnings.append(f"Could not determine topk for {method_name} in {sheet_name}")
                    continue
            else:
                k = param_source

            if k not in PARAM_VALUES:
                # Only keep the original parameter values; silently skip extras.
                continue

            for row in data_rows:
                if len(row) <= max(cols.values()):
                    continue
                ds_raw = (row[cols["dataset"]] or "").strip()
                if not ds_raw:
                    continue
                ds_norm = normalize_dataset(ds_raw)
                if ds_norm not in TARGET_DATASET_MAP:
                    continue
                ds_out = TARGET_DATASET_MAP[ds_norm]
                data[method_name][k][ds_out]["accuracy"] = fmt_accuracy(row[cols["accuracy"]])
                data[method_name][k][ds_out]["token"] = fmt_token(row[cols["token"]])
                data[method_name][k][ds_out]["time"] = fmt_time(row[cols["time"]])

    # Write markdown.
    target_headers = [output_name for _, output_name in TARGET_DATASETS]
    lines: list[str] = []
    lines.append("# Impact of topk\n\n")

    for method_name in METHOD_NAME_MAP.values():
        for k in PARAM_VALUES:
            lines.append(f"{method_name}_topk={k}\n")
            lines.append("\n")  # blank line before table
            lines.append("|" + "|".join([""] + target_headers) + "|\n")
            lines.append("|" + "|".join(["---"] * (len(target_headers) + 1)) + "|\n")
            for metric, label in (("accuracy", "accuracy"), ("token", "token/query"), ("time", "second/query")):
                cells = [label] + [data[method_name][k][h][metric] for h in target_headers]
                lines.append("|" + "|".join(cells) + "|\n")
            lines.append("\n")

    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    with OUTPUT_PATH.open("w", encoding="utf-8") as f:
        f.writelines(lines)

    print(f"Written {OUTPUT_PATH}")
    if warnings:
        print("Warnings:")
        for w in warnings:
            print(f"  - {w}")

    return 0


if __name__ == "__main__":
    sys.exit(main())
