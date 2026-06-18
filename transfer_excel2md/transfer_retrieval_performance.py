#!/usr/bin/env python3
"""
Transfer the "deepseek3.2 实验数据（global）" sheet from
original_excel/RAG实验数据记录.xlsx into original_data/retrieval_performance.md.

Outputs 10 methods × 6 datasets (accuracy, token/query, second/query).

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
SHEET_NAME = "deepseek3.2 实验数据（global）"
OUTPUT_PATH = ROOT / "original_data" / "retrieval_performance.md"

# Target datasets: (excel_name, output_header)
TARGET_DATASETS = [
    ("FinanceBench", "FinanceBench"),
    ("QASPER", "QASPER"),
    ("SyllabusQA", "SyllabusQA"),
    ("LegalBench-cuad", "LegalBench-cuad"),
    ("VersionRAG", "VersionRAG"),
    ("HotpotQA", "HotpotQA"),
]

# Map the Excel method name (first cell of each block) to the desired markdown label.
METHOD_NAME_MAP = {
    "deepRead+global改造": "deepread",
    "ov bot token极致精简版（无reference边的功能）": "vikingrag",
    "ov bot token极致精简版 - reference边learned版本": "vikingrag-r",
    "ov bot token极致精简版- reference边 learned；基于条件判断是否agentic": "vikingrag-rc",
    "Kohaku": "kohaku",
    "LightRAG": "lightRAG",
    "HippoRAG 2": "hippoRAG2",
    "LangChain SQL Agent": "langchain-sql-agent",
    "naiveRAG": "naiveRAG",
}

# Column indices (0-based) in the Excel sheet.
COL_DATASET = 3      # D
COL_ACCURACY = 7     # H
COL_TIME = 8         # I
COL_TOKEN = 9        # J


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------
def normalize_dataset(name: str) -> str:
    """Normalize a dataset name for matching."""
    return re.sub(r"\s+", "", name.strip()).lower()


TARGET_DATASET_MAP = {
    normalize_dataset(excel_name): output_name
    for excel_name, output_name in TARGET_DATASETS
}


def parse_number(value):
    """Extract a numeric value from an Excel cell; return float/int or ''."""
    if value is None:
        return ""
    if isinstance(value, bool):
        return ""
    if isinstance(value, (int, float)):
        return value

    s = str(value).strip()
    if not s:
        return ""

    # Expressions like "(40612+1152)=41764" -> take the right-hand side.
    if "=" in s:
        s = s.split("=")[-1].strip()

    # Drop trailing unit letters (e.g. "52.1s", ">10h" is not numeric).
    s = re.sub(r"(?<=\d)\s*[a-zA-Z]+$", "", s)

    # Remove commas and stray spaces.
    s = s.replace(",", "").replace(" ", "")

    if not s or s.startswith(">") or s.startswith("<"):
        return ""

    try:
        f = float(s)
        if f.is_integer():
            return int(f)
        return f
    except ValueError:
        return ""


def fmt_accuracy(value) -> str:
    num = parse_number(value)
    if num == "":
        return "0"
    # Up to 4 decimals, strip trailing zeros for readability.
    text = f"{num:.4f}"
    text = text.rstrip("0").rstrip(".")
    return text


def fmt_token(value) -> str:
    num = parse_number(value)
    if num == "":
        return "0"
    return f"{int(round(num)):d}"


def fmt_time(value) -> str:
    num = parse_number(value)
    if num == "":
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


def resolve_references(raw_data: dict[str, dict[str, dict[str, object]]]) -> None:
    """Replace Chinese reference strings with concrete values from sibling methods."""
    ref_map = {
        "vikingrag-r": "vikingrag",
        "vikingrag-rc": "vikingrag-r",
    }
    for method in ("vikingrag-r", "vikingrag-rc"):
        ref_method = ref_map[method]
        for ds_out, metrics in raw_data[method].items():
            for metric, value in metrics.items():
                if not isinstance(value, str):
                    continue
                if "和VikingRAG-R一样" in value:
                    metrics[metric] = raw_data[ref_method][ds_out][metric]
                elif "和VikingRAG一样" in value:
                    metrics[metric] = raw_data["vikingrag"][ds_out][metric]


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------
def main() -> int:
    if not EXCEL_PATH.exists():
        print(f"Excel file not found: {EXCEL_PATH}", file=sys.stderr)
        return 1

    wb = CalamineWorkbook.from_path(str(EXCEL_PATH))
    if SHEET_NAME not in wb.sheet_names:
        print(
            f"Sheet '{SHEET_NAME}' not found. Available sheets: {wb.sheet_names}",
            file=sys.stderr,
        )
        return 1

    ws = wb.get_sheet_by_name(SHEET_NAME)
    rows = ws.to_python()
    blocks = read_blocks(rows)

    # Prepare output: preserve the order defined in TARGET_DATASETS.
    target_headers = [output_name for _, output_name in TARGET_DATASETS]

    # raw_data[method][dataset][metric] = raw Excel value (may be a reference string)
    raw_data: dict[str, dict[str, dict[str, object]]] = {
        method: {ds_out: {"accuracy": None, "token": None, "time": None}
                  for _, ds_out in TARGET_DATASETS}
        for method in METHOD_NAME_MAP.values()
    }
    warnings: list[str] = []

    for excel_name, data_rows in blocks:
        method_name = METHOD_NAME_MAP.get(excel_name)
        if method_name is None:
            warnings.append(f"Unmapped method name: {excel_name!r}")
            continue

        for row in data_rows:
            if len(row) <= max(COL_DATASET, COL_ACCURACY, COL_TIME, COL_TOKEN):
                continue
            ds_raw = (row[COL_DATASET] or "").strip()
            if not ds_raw:
                continue
            ds_norm = normalize_dataset(ds_raw)
            if ds_norm not in TARGET_DATASET_MAP:
                continue
            ds_out = TARGET_DATASET_MAP[ds_norm]
            raw_data[method_name][ds_out]["accuracy"] = row[COL_ACCURACY]
            raw_data[method_name][ds_out]["token"] = row[COL_TOKEN]
            raw_data[method_name][ds_out]["time"] = row[COL_TIME]

    # Resolve reference strings like "和VikingRAG一样" / "和VikingRAG-R一样".
    resolve_references(raw_data)

    lines: list[str] = []

    for method_name in METHOD_NAME_MAP.values():
        lines.append(f"{method_name}\n")
        lines.append("\n")  # blank line before table
        lines.append("|" + "|".join([""] + target_headers) + "|\n")
        lines.append("|" + "|".join(["---"] * (len(target_headers) + 1)) + "|\n")
        metric_formatters = {
            "accuracy": ("accuracy", fmt_accuracy),
            "token": ("token/query", fmt_token),
            "time": ("second/query", fmt_time),
        }
        for metric, (row_label, formatter) in metric_formatters.items():
            cells = [row_label] + [
                formatter(raw_data[method_name][h][metric])
                for h in target_headers
            ]
            lines.append("|" + "|".join(cells) + "|\n")
        lines.append("\n")

    # Write to output file.
    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    with OUTPUT_PATH.open("w", encoding="utf-8") as f:
        f.writelines(lines)

    print(f"Written {OUTPUT_PATH}")
    print(f"Methods exported: {len(blocks)}")
    if warnings:
        print("Warnings:")
        for w in warnings:
            print(f"  - {w}")

    return 0


if __name__ == "__main__":
    sys.exit(main())
