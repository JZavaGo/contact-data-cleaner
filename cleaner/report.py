LINES = [
    ("rows_in", "Rows read"),
    ("blank_rows", "Blank rows skipped"),
    ("email_typos_fixed", "Email domain typos fixed"),
    ("invalid_emails", "Invalid emails removed"),
    ("invalid_phones", "Invalid phones removed"),
    ("invalid_dates", "Invalid dates removed"),
    ("no_contact", "Rejected: no valid email or phone"),
    ("duplicates", "Rejected: duplicates"),
    ("rows_out", "Clean rows"),
]


def format_report(report, source_name=""):
    width = max(len(label) for _, label in LINES)
    lines = [f"Data quality report{': ' + source_name if source_name else ''}", ""]
    for key, label in LINES:
        lines.append(f"{label:<{width}}  {report.get(key, 0):>7,}")
    if report.get("rows_in"):
        kept = report["rows_out"] / (report["rows_in"] - report["blank_rows"])
        lines += ["", f"{kept:.1%} of non-blank rows kept"]
    return "\n".join(lines) + "\n"
