import pandas as pd
import pytest

from cleaner.columns import standardize_columns
from cleaner.files import read_table, write_outputs
from cleaner.pipeline import clean_contacts


@pytest.fixture
def raw():
    return pd.DataFrame({
        "Nombre Completo": ["ANA LÓPEZ", "Luis Reyes", "ana lópez", "Karla Paz", None, "Óscar Cruz", "Diego Mejía"],
        "Correo": ["ana.lopez@gmial.com", "luis@empresa.hn", "ANA.LOPEZ@GMAIL.COM", "not-an-email", None, None, "diego@gmail.com"],
        "Teléfono": ["9435-6736", None, "+504 9435 6736", "123", None, "8800-1122", "(504) 88001122"],
        "Ciudad": ["SPS", "Tegus", None, "ceiba", None, "Choloma", None],
        "Fecha Registro": ["15/10/2025", "2025-10-20", None, "ayer", None, None, "01/11/2025"],
        "Campaña": ["Tarjeta Oro", "Seguro Auto", "Tarjeta Oro", "Seguro Auto", None, "Tarjeta Oro", "Seguro Auto"],
    })


def test_standardize_columns(raw):
    df = standardize_columns(raw)
    assert {"name", "email", "phone", "city", "signup_date", "Campaña"} <= set(df.columns)


def test_standardize_columns_requires_contact_column():
    with pytest.raises(ValueError):
        standardize_columns(pd.DataFrame({"Nombre": ["Ana"], "Ciudad": ["SPS"]}))


def test_report_counts(raw):
    _, _, report = clean_contacts(raw)
    assert report["rows_in"] == 7
    assert report["blank_rows"] == 1
    assert report["email_typos_fixed"] == 1
    assert report["invalid_emails"] == 1
    assert report["invalid_phones"] == 1
    assert report["invalid_dates"] == 1
    assert report["no_contact"] == 1
    assert report["duplicates"] == 2
    assert report["rows_out"] == 3
    assert report["rows_rejected"] == 3


def test_duplicates_keep_most_complete_record(raw):
    clean, rejected, _ = clean_contacts(raw)
    ana = clean[clean["email"] == "ana.lopez@gmail.com"].iloc[0]
    assert ana["name"] == "Ana López"
    assert ana["city"] == "San Pedro Sula"
    assert ana["signup_date"] == "2025-10-15"

    reasons = rejected.set_index("source_row")["reason"]
    assert reasons[4] == "duplicate of row 2"
    assert reasons[7] == "duplicate of row 8"


def test_rejected_rows_keep_original_values(raw):
    _, rejected, _ = clean_contacts(raw)
    karla = rejected[rejected["source_row"] == 5].iloc[0]
    assert karla["email"] == "not-an-email"
    assert karla["reason"] == "no valid email or phone"


def test_extra_columns_pass_through(raw):
    clean, _, _ = clean_contacts(raw)
    assert list(clean.columns) == [
        "name", "email", "phone", "phone_type", "city", "signup_date", "Campaña", "issues"
    ]


def test_csv_round_trip(tmp_path, raw):
    source = tmp_path / "leads.csv"
    raw.to_csv(source, index=False, sep=";")
    clean, rejected, report = clean_contacts(read_table(source))
    paths = write_outputs(clean, rejected, report, source, tmp_path / "out")
    assert paths["clean"].exists() and paths["rejected"].exists()
    assert pd.read_csv(paths["clean"]).shape[0] == 3


def test_excel_output(tmp_path, raw):
    source = tmp_path / "leads.xlsx"
    raw.to_excel(source, index=False)
    clean, rejected, report = clean_contacts(read_table(source))
    paths = write_outputs(clean, rejected, report, source, tmp_path / "out")
    sheets = pd.read_excel(paths["clean"], sheet_name=None)
    assert set(sheets) == {"Clean", "Rejected", "Summary"}
    assert len(sheets["Clean"]) == 3
