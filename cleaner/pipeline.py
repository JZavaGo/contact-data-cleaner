import pandas as pd

from .columns import ALIASES, standardize_columns
from .validators import (
    clean_city,
    clean_name,
    clean_text,
    fix_email_domain,
    is_valid_email,
    normalize_email,
    normalize_phone,
    parse_date,
    phone_type,
)

OUTPUT_COLUMNS = ["name", "email", "phone", "phone_type", "city", "signup_date"]


def filled(value):
    if isinstance(value, str):
        return clean_text(value) is not None
    return pd.notna(value)


def clean_contacts(raw):
    raw = standardize_columns(raw)
    report = {"rows_in": len(raw)}

    blank = ~raw.map(filled).any(axis=1)
    raw = raw[~blank]
    report["blank_rows"] = int(blank.sum())

    df = raw.copy()
    for column in df.columns:
        if column not in ALIASES:
            df[column] = df[column].map(clean_text)

    df["name"] = df["name"].map(clean_name)
    df["city"] = df["city"].map(clean_city)
    df["signup_date"] = df["signup_date"].map(parse_date)

    emails = df["email"].map(normalize_email)
    fixed = emails.map(fix_email_domain)
    df["email"] = fixed.where(fixed.map(is_valid_email))
    df["phone"] = df["phone"].map(normalize_phone)
    df["phone_type"] = df["phone"].map(phone_type)

    problems = {
        "invalid email": raw["email"].map(filled) & df["email"].isna(),
        "invalid phone": raw["phone"].map(filled) & df["phone"].isna(),
        "invalid date": raw["signup_date"].map(filled) & df["signup_date"].isna(),
    }
    df["issues"] = [
        "; ".join(label for label, mask in problems.items() if mask[idx]) or None
        for idx in df.index
    ]
    report["email_typos_fixed"] = int((df["email"].notna() & (emails != fixed)).sum())
    report["invalid_emails"] = int(problems["invalid email"].sum())
    report["invalid_phones"] = int(problems["invalid phone"].sum())
    report["invalid_dates"] = int(problems["invalid date"].sum())

    no_contact = df["email"].isna() & df["phone"].isna()
    rejected = [raw[no_contact].assign(reason="no valid email or phone")]
    df = df[~no_contact]
    report["no_contact"] = int(no_contact.sum())

    df, duplicates = drop_duplicates(df)
    rejected.append(raw.loc[duplicates.index].assign(reason=duplicates))
    report["duplicates"] = len(duplicates)

    extra = [c for c in df.columns if c not in OUTPUT_COLUMNS + ["issues"]]
    clean = df[OUTPUT_COLUMNS + extra + ["issues"]].sort_index().reset_index(drop=True)

    rejected = pd.concat(rejected).sort_index()
    rejected.insert(0, "source_row", rejected.index + 2)
    rejected = rejected.reset_index(drop=True)

    report["rows_out"] = len(clean)
    report["rows_rejected"] = len(rejected)
    return clean, rejected, report


def drop_duplicates(df):
    """Keep the most complete record when rows share an email or a phone number."""
    completeness = df[OUTPUT_COLUMNS].notna().sum(axis=1)
    order = completeness.sort_values(ascending=False, kind="stable").index

    seen_emails, seen_phones = {}, {}
    keep, dropped = [], {}
    for idx in order:
        email, phone = df.at[idx, "email"], df.at[idx, "phone"]
        match = seen_emails.get(email) if pd.notna(email) else None
        if match is None and pd.notna(phone):
            match = seen_phones.get(phone)
        if match is not None:
            dropped[idx] = f"duplicate of row {match + 2}"
            continue
        keep.append(idx)
        if pd.notna(email):
            seen_emails.setdefault(email, idx)
        if pd.notna(phone):
            seen_phones.setdefault(phone, idx)

    return df.loc[keep], pd.Series(dropped, dtype=object)
