#!/usr/bin/env python3
"""
Transfer different-LLM comparison metrics from two sheets of
original_excel/RAG实验数据记录.xlsx into original_data/different_LLMs.md.

Sheets used:
    - deepseek3.2 实验数据（global）(变化LLM)  -> Seed-2.0-pro, GLM4.7, GPT4.2
    - deepseek3.2 实验数据（global）            -> deepseek 3.2 (baseline)

Outputs 3 LLMs × 9 algorithms. Values are taken from the VersionRAG dataset.
Rows: accuracy, token/query, second/query. Missing values are filled with 0.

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
OUTPUT_PATH = ROOT / "original_data" / "different_LLMs.md"

# Dataset used for the LLM comparison table.
TARGET_DATASET = "VersionRAG"

LLM_NAME_MAP = {
    "Seed-2.0-pro": "Seed-2.0-pro",
    "GLM4.7": "GLM4.7",
    "GPT5.5": "GPT5.5",
}

LLM_ORDER = ["Seed-2.0-pro", "GLM4.7", "GPT5.5"]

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

SHEETS = [
    ("deepseek3.2 实验数据（global）(变化LLM)", {"dataset": 3, "accuracy": 6, "time": 7, "token": 8}),
]


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------
def normalize(name: str) -> str:
    return re.sub(r"\s+", "", name.strip()).lower()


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

    # data[llm][method] -> metrics
    data: dict[str, dict[str, dict[str, str]]] = {
        llm: {method: {"accuracy": "0", "token": "0", "time": "0"} for method in METHOD_NAME_MAP.values()}
        for llm in LLM_ORDER
    }

    warnings: list[str] = []
    target_norm = normalize(TARGET_DATASET)

    for sheet_name, cols in SHEETS:
        if sheet_name not in wb.sheet_names:
            warnings.append(f"Sheet not found: {sheet_name}")
            continue

        ws = wb.get_sheet_by_name(sheet_name)
        rows = ws.to_python()
        blocks = read_blocks(rows)

        for excel_name, data_rows in blocks:
            method_name = METHOD_NAME_MAP.get(excel_name)
            if method_name is None:
                continue

            # Determine LLM from the first data row (column B).
            llm_raw = ""
            if data_rows and len(data_rows[0]) > 1:
                llm_raw = (data_rows[0][1] or "").strip()
            llm_name = LLM_NAME_MAP.get(llm_raw)
            if llm_name is None:
                warnings.append(f"Unmapped LLM name {llm_raw!r} for {method_name} in {sheet_name}")
                continue

            for row in data_rows:
                if len(row) <= max(cols.values()):
                    continue
                ds_raw = (row[cols["dataset"]] or "").strip()
                if normalize(ds_raw) != target_norm:
                    continue
                data[llm_name][method_name]["accuracy"] = fmt_accuracy(row[cols["accuracy"]])
                data[llm_name][method_name]["time"] = fmt_time(row[cols["time"]])
                data[llm_name][method_name]["token"] = fmt_token(row[cols["token"]])

    # Write markdown.
    method_headers = list(METHOD_NAME_MAP.values())
    lines: list[str] = []
    lines.append("# Different LLMs\n\n")

    for llm in LLM_ORDER:
        lines.append(f"{llm}\n")
        lines.append("\n")  # blank line before table
        lines.append("|" + "|".join([""] + method_headers) + "|\n")
        lines.append("|" + "|".join(["---"] * (len(method_headers) + 1)) + "|\n")
        for metric, label in (("accuracy", "accuracy"), ("time", "second/query"), ("token", "token/query")):
            cells = [label] + [data[llm][m][metric] for m in method_headers]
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
