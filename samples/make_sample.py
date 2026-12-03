import csv
import random
from datetime import date, timedelta
from pathlib import Path

FIRST = ["José", "María", "Carlos", "Ana", "Luis", "Daniela", "Kevin", "Gabriela", "Fernando",
         "Sofía", "Andrea", "Javier", "Valeria", "Ricardo", "Paola", "Diego", "Karla", "Óscar"]
LAST = ["López", "Hernández", "Martínez", "Reyes", "Flores", "Pineda", "Zelaya", "Aguilar",
        "Mejía", "Castro", "de la Cruz", "Rodríguez", "Paz", "Romero", "del Cid"]
DOMAINS = ["gmail.com", "hotmail.com", "yahoo.com", "outlook.com", "empresa.hn"]
TYPOS = ["gmial.com", "hotmial.com", "gmail.con", "yaho.com", "outlok.com"]
CITIES = {
    "San Pedro Sula": ["San Pedro Sula", "SPS", "san pedro", "S.P.S.", "SAN PEDRO SULA"],
    "Tegucigalpa": ["Tegucigalpa", "Tegus", "tegucigalpa M.D.C.", "TGU"],
    "La Ceiba": ["La Ceiba", "ceiba", "LA CEIBA"],
    "Choloma": ["Choloma", "choloma "],
    "El Progreso": ["El Progreso", "progreso"],
    "Puerto Cortés": ["Puerto Cortes", "Pto. Cortés"],
    "Comayagua": ["Comayagua"],
}
CAMPAIGNS = ["Tarjeta Oro", "Seguro Auto", "Plan Móvil 5G", "Préstamo Personal"]


def messy_name(rng, first, last):
    name = f"{first} {last}"
    style = rng.random()
    if style < 0.15:
        return name.upper()
    if style < 0.3:
        return "  " + name.lower() + " "
    if style < 0.4:
        return name.replace(" ", "   ", 1)
    return name


def messy_email(rng, first, last):
    roll = rng.random()
    if roll < 0.12:
        return ""
    user = f"{first}.{last}".lower().replace(" ", "")
    user = user.translate(str.maketrans("áéíóúñ", "aeioun"))
    user += str(rng.randint(1, 99)) if rng.random() < 0.4 else ""
    if roll < 0.18:
        return rng.choice([f"{user}@", f"{user} gmail.com", "N/A", f"{user}@@gmail.com"])
    domain = rng.choice(TYPOS) if roll < 0.24 else rng.choice(DOMAINS)
    email = f"{user}@{domain}"
    return email.upper() if rng.random() < 0.1 else email


def messy_phone(rng):
    roll = rng.random()
    if roll < 0.08:
        return ""
    first = "2" if rng.random() < 0.15 else rng.choice("3789")
    digits = first + "".join(rng.choice("0123456789") for _ in range(7))
    if roll < 0.14:
        return digits[:7]
    if roll < 0.17:
        return "1" + digits[1:]
    return rng.choice([
        f"{digits[:4]}-{digits[4:]}",
        f"+504 {digits[:4]} {digits[4:]}",
        f"(504) {digits}",
        f"504-{digits[:4]}-{digits[4:]}",
        digits,
        f"00504{digits}",
    ])


def messy_date(rng):
    roll = rng.random()
    if roll < 0.05:
        return ""
    day = date(2025, 1, 1) + timedelta(days=rng.randint(0, 600))
    if roll < 0.08:
        return rng.choice(["31/02/2025", "ayer", "2025-13-01"])
    fmt = rng.choice(["%d/%m/%Y", "%Y-%m-%d", "%d-%m-%Y", "%d/%m/%y", "%d %b %Y"])
    return day.strftime(fmt)


def make_rows(rng, count):
    rows = []
    for _ in range(count):
        first, last = rng.choice(FIRST), f"{rng.choice(LAST)} {rng.choice(LAST)}"
        city = rng.choice(list(CITIES))
        rows.append([
            messy_name(rng, first, last),
            messy_email(rng, first, last),
            messy_phone(rng),
            rng.choice(CITIES[city]) if rng.random() > 0.05 else "",
            messy_date(rng),
            rng.choice(CAMPAIGNS),
        ])

    for row in rng.sample(rows, k=count // 12):
        copy = list(row)
        copy[0] = copy[0].strip().title()
        copy[1] = copy[1].upper()
        copy[rng.choice([3, 4])] = ""
        rows.append(copy)

    for i in rng.sample(range(len(rows)), k=6):
        rows.insert(i, ["", "", "", "", "", ""])

    rng.shuffle(rows)
    return rows


def main():
    rng = random.Random(42)
    out = Path(__file__).parent / "leads_raw.csv"
    header = ["Nombre Completo", "Correo", "Teléfono", "Ciudad", "Fecha Registro", "Campaña"]
    with out.open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f, delimiter=";")
        writer.writerow(header)
        writer.writerows(make_rows(rng, 400))
    print(f"Wrote {out}")


if __name__ == "__main__":
    main()
