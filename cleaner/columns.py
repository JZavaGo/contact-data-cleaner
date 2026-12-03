from .validators import match_key

ALIASES = {
    "name": ["name", "full name", "nombre", "nombre completo", "cliente", "customer", "contact"],
    "email": ["email", "e mail", "mail", "correo", "correo electronico", "email address"],
    "phone": ["phone", "phone number", "telefono", "tel", "celular", "cel", "mobile", "movil"],
    "city": ["city", "ciudad", "municipio", "town"],
    "signup_date": ["signup date", "date", "fecha", "fecha registro", "fecha de registro",
                    "registration date", "created", "created at"],
}

LOOKUP = {match_key(alias): column for column, aliases in ALIASES.items() for alias in aliases}


def standardize_columns(df):
    renamed = {}
    used = set()
    for original in df.columns:
        target = LOOKUP.get(match_key(str(original)))
        if target and target not in used:
            renamed[original] = target
            used.add(target)
        else:
            renamed[original] = str(original).strip()

    df = df.rename(columns=renamed)
    if "email" not in df.columns and "phone" not in df.columns:
        raise ValueError("Could not find an email or phone column in the file.")
    for column in ALIASES:
        if column not in df.columns:
            df[column] = None
    return df
