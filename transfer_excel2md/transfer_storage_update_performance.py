#!/usr/bin/env python3
"""
Transfer storage & update metrics from the "deepseek3.2 实验数据（global）" sheet
into original_data/storage&update_performance.md.

Same 9 methods and 6 datasets as retrieval_performance.md.
Missing values are filled with 0.

Column layout (after Excel update):
    L  insert time/doc
    N  insert token/doc
    O  delete time/doc
    P  delete token/doc
    Q  query_ready memory (MB)  -> Internal Mem. (MB)
    R  index disk usage (MB)    -> ExternalMem. (MB)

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
OUTPUT_PATH = ROOT / "original_data" / "storage&update_performance.md"

# Target datasets: (excel_name, output_header)
TARGET_DATASETS = [
    ("FinanceBench", "FinanceBench"),
    ("QASPER", "QASPER"),
    ("SyllabusQA", "SyllabusQA"),
    ("LegalBench-cuad", "LegalBench-cuad"),
    ("VersionRAG", "VersionRAG"),
    ("HotpotQA", "HotpotQA"),
]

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
COL_DATASET = 3                # D
COL_INSERT_TIME_DOC = 11       # L
COL_INSERT_TOKEN_DOC = 13      # N
COL_DELETE_TIME_DOC = 14       # O
COL_DELETE_TOKEN_DOC = 15      # P
COL_INTERNAL_MEM = 16          # Q
COL_EXTERNAL_MEM = 17          # R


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

    # Expressions like "(40612+1152)=41764" -> take the right-hand side.
    if "=" in s:
        s = s.split("=")[-1].strip()

    # Extract leading numeric part from strings like "57016(>10h)".
    m = re.match(r"^([+-]?\d+(?:\.\d+)?)", s.replace(",", ""))
    if m:
        s = m.group(1)
    else:
        # Drop trailing unit letters (e.g. "52.1s", ">10h").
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


def fmt_number(value, decimals: int = 2) -> str:
    num = parse_number(value)
    if decimals == 0:
        return f"{int(round(num)):d}"
    text = f"{num:.{decimals}f}"
    # Strip unnecessary trailing zeros for readability, but keep at least one decimal.
    text = text.rstrip("0").rstrip(".")
    if "." not in text:
        text += ".0"
    return text


def fmt_insert_time(value) -> str:
    return fmt_number(value, decimals=2)


def fmt_insert_token(value) -> str:
    return fmt_number(value, decimals=0)


def fmt_delete_time(value) -> str:
    return fmt_number(value, decimals=4)


def fmt_delete_token(value) -> str:
    return fmt_number(value, decimals=0)


def fmt_storage(value) -> str:
    return fmt_number(value, decimals=0)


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
    # Resolve in order so vikingrag-r becomes concrete before vikingrag-rc uses it.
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


def _is_missing(value) -> bool:
    """Return True if an Excel cell value should be treated as missing."""
    if value is None:
        return True
    if isinstance(value, str) and value.strip() == "":
        return True
    return False


def apply_inheritance_rules(raw_data: dict[str, dict[str, dict[str, object]]]) -> None:
    """
    Fill missing metrics for VikingRAG variants based on inheritance rules:
      - vikingrag-r: first 5 metrics inherit from vikingrag
      - vikingrag-rc: first 5 metrics inherit from vikingrag,
                      external_mem inherits from vikingrag-r
    """
    first_five = (
        "insert_time",
        "insert_token",
        "delete_time",
        "delete_token",
        "internal_mem",
    )

    for method, ref_method in (("vikingrag-r", "vikingrag"), ("vikingrag-rc", "vikingrag")):
        if method not in raw_data or ref_method not in raw_data:
            continue
        for ds_out, metrics in raw_data[method].items():
            ref_metrics = raw_data[ref_method].get(ds_out, {})
            for metric in first_five:
                if _is_missing(metrics.get(metric)) and metric in ref_metrics:
                    metrics[metric] = ref_metrics[metric]

    # vikingrag-rc external_mem inherits from vikingrag-r.
    if "vikingrag-rc" in raw_data and "vikingrag-r" in raw_data:
        for ds_out, metrics in raw_data["vikingrag-rc"].items():
            if _is_missing(metrics.get("external_mem")):
                metrics["external_mem"] = raw_data["vikingrag-r"][ds_out].get("external_mem")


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

    target_headers = [output_name for _, output_name in TARGET_DATASETS]

    # raw_data[method][dataset][metric] = raw Excel value (may be a reference string)
    raw_data: dict[str, dict[str, dict[str, object]]] = {
        method: {ds_out: {
            "insert_time": None,
            "insert_token": None,
            "delete_time": None,
            "delete_token": None,
            "internal_mem": None,
            "external_mem": None,
        } for _, ds_out in TARGET_DATASETS}
        for method in METHOD_NAME_MAP.values()
    }
    warnings: list[str] = []

    for excel_name, data_rows in blocks:
        method_name = METHOD_NAME_MAP.get(excel_name)
        if method_name is None:
            warnings.append(f"Unmapped method name: {excel_name!r}")
            continue

        for row in data_rows:
            if len(row) <= max(COL_DATASET, COL_INSERT_TIME_DOC,
                               COL_INSERT_TOKEN_DOC, COL_DELETE_TIME_DOC,
                               COL_DELETE_TOKEN_DOC, COL_INTERNAL_MEM,
                               COL_EXTERNAL_MEM):
                continue
            ds_raw = (row[COL_DATASET] or "").strip()
            if not ds_raw:
                continue
            ds_norm = normalize_dataset(ds_raw)
            if ds_norm not in TARGET_DATASET_MAP:
                continue
            ds_out = TARGET_DATASET_MAP[ds_norm]

            raw_data[method_name][ds_out]["insert_time"] = row[COL_INSERT_TIME_DOC]
            raw_data[method_name][ds_out]["insert_token"] = row[COL_INSERT_TOKEN_DOC]
            raw_data[method_name][ds_out]["delete_time"] = row[COL_DELETE_TIME_DOC]
            raw_data[method_name][ds_out]["delete_token"] = row[COL_DELETE_TOKEN_DOC]
            raw_data[method_name][ds_out]["internal_mem"] = row[COL_INTERNAL_MEM]
            raw_data[method_name][ds_out]["external_mem"] = row[COL_EXTERNAL_MEM]

    # Resolve reference strings like "和VikingRAG一样" / "和VikingRAG-R一样".
    resolve_references(raw_data)
    # Fill remaining empty cells for VikingRAG variants by inheritance.
    apply_inheritance_rules(raw_data)

    lines: list[str] = []
    lines.append("# Storage and update performance\n\n")

    for method_name in METHOD_NAME_MAP.values():
        lines.append(f"{method_name}\n")
        lines.append("\n")  # blank line before table
        lines.append("|" + "|".join([""] + target_headers) + "|\n")
        lines.append("|" + "|".join(["---"] * (len(target_headers) + 1)) + "|\n")

        metric_rows = [
            ("insert time(s)/doc", "insert_time", fmt_insert_time),
            ("insert token/doc", "insert_token", fmt_insert_token),
            ("delete time(s)/doc", "delete_time", fmt_delete_time),
            ("delete token/doc", "delete_token", fmt_delete_token),
            ("Internal Mem. (MB)", "internal_mem", fmt_storage),
            ("ExternalMem. (MB)", "external_mem", fmt_storage),
        ]
        for label, key, formatter in metric_rows:
            cells = [label] + [
                formatter(raw_data[method_name][h][key])
                for h in target_headers
            ]
            lines.append("|" + "|".join(cells) + "|\n")
        lines.append("\n")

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
