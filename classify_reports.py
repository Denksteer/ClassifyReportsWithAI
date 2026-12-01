#!/usr/bin/env python3
"""Classify text and Markdown reports with a local Ollama model."""

import argparse
import csv
import json
import os
from pathlib import Path

from ollama import chat


CATEGORIES = {"bug", "question", "feature_request"}
DEFAULT_MODEL = "gemma4"


def classify_report(filename: str, text: str, model: str) -> tuple[str, str]:
    response = chat(
        model=model,
        format="json",
        messages=[
            {
                "role": "system",
                "content": (
                    "Classify the report into exactly one category: bug, question, "
                    "or feature_request. Return only a JSON object with the keys "
                    '"category" and "summary". The summary must be one short '
                    "sentence explaining the classification."
                ),
            },
            {
                "role": "user",
                "content": f"Report filename: {filename}\n\nReport:\n{text}",
            },
        ],
    )
    content = response.message.content
    result = json.loads(content)

    category = result.get("category")
    summary = result.get("summary")
    if category not in CATEGORIES:
        raise ValueError(
            f"Model returned invalid category for {filename!r}: {category!r}"
        )
    if not isinstance(summary, str) or not summary.strip():
        raise ValueError(f"Model returned an empty summary for {filename!r}")

    return category, " ".join(summary.split())


def classify_folder(folder: Path, model: str) -> Path:
    report_paths = sorted(
        (
            path
            for path in folder.iterdir()
            if path.is_file() and path.suffix.lower() in {".txt", ".md"}
        ),
        key=lambda path: path.name.lower(),
    )
    if not report_paths:
        raise FileNotFoundError(f"No .txt or .md reports found in {folder}")

    rows = []
    for path in report_paths:
        text = path.read_text(encoding="utf-8")
        category, summary = classify_report(path.name, text, model)
        rows.append(
            {"filename": path.name, "category": category, "summary": summary}
        )

    output_path = folder / "classification_summary.csv"
    with output_path.open("w", newline="", encoding="utf-8") as csv_file:
        writer = csv.DictWriter(
            csv_file, fieldnames=["filename", "category", "summary"]
        )
        writer.writeheader()
        writer.writerows(rows)
    return output_path


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Classify .txt and .md reports using an Ollama model."
    )
    parser.add_argument(
        "folder",
        nargs="?",
        type=Path,
        default=Path("./reports"),
        help="folder containing reports (default: ./reports)",
    )
    parser.add_argument(
        "--model",
        default=os.environ.get("OLLAMA_MODEL", DEFAULT_MODEL),
        help=f"Ollama model name (default: {DEFAULT_MODEL}, or OLLAMA_MODEL)",
    )
    args = parser.parse_args()

    folder = args.folder.expanduser().resolve()
    if not folder.is_dir():
        parser.error(f"not a directory: {folder}")

    output_path = classify_folder(folder, args.model)
    print(f"Classified reports saved to: {output_path}")


if __name__ == "__main__":
    main()
