import json
from pathlib import Path

import pandas as pd

from .report import format_report


def read_table(path, sheet=None):
    path = Path(path)
    suffix = path.suffix.lower()
    if suffix in (".xlsx", ".xlsm", ".xls"):
        return pd.read_excel(path, sheet_name=sheet or 0, dtype=object)
    if suffix in (".csv", ".txt"):
        for encoding in ("utf-8-sig", "latin-1"):
            try:
                return pd.read_csv(path, sep=None, engine="python", dtype=str, encoding=encoding)
            except UnicodeDecodeError:
                continue
    raise ValueError(f"Unsupported file type: {path.suffix}")


def write_outputs(clean, rejected, report, source, out_dir, as_excel=None):
    source = Path(source)
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    if as_excel is None:
        as_excel = source.suffix.lower() in (".xlsx", ".xlsm", ".xls")

    stem = source.stem
    paths = {}
    if as_excel:
        paths["clean"] = out_dir / f"{stem}_clean.xlsx"
        with pd.ExcelWriter(paths["clean"], engine="openpyxl") as writer:
            clean.to_excel(writer, sheet_name="Clean", index=False)
            rejected.to_excel(writer, sheet_name="Rejected", index=False)
            summary = pd.DataFrame(list(report.items()), columns=["check", "rows"])
            summary.to_excel(writer, sheet_name="Summary", index=False)
            for ws in writer.sheets.values():
                for column in ws.columns:
                    width = max(len(str(c.value or "")) for c in column) + 2
                    ws.column_dimensions[column[0].column_letter].width = min(width, 45)
                ws.freeze_panes = "A2"
    else:
        paths["clean"] = out_dir / f"{stem}_clean.csv"
        paths["rejected"] = out_dir / f"{stem}_rejected.csv"
        clean.to_csv(paths["clean"], index=False, encoding="utf-8-sig")
        rejected.to_csv(paths["rejected"], index=False, encoding="utf-8-sig")

    paths["report"] = out_dir / f"{stem}_report.txt"
    paths["report"].write_text(format_report(report, source.name), encoding="utf-8")
    (out_dir / f"{stem}_report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    return paths
