"""
Läser och sparar produkter i CSV-filen db_zara.csv.

__author__ = "Carolina Hedberg"
__version__ = "1.0.3"
__email__ = "carolina.hedberg@elev.ga.dbgy.se"
"""

import csv

from bcolors import bcolors
from helpers import color_text, show_message

DATABASE_FILE = "db_zara.csv"

FIELDNAMES = [
    "id", "name", "category", "color",
    "size", "desc", "price", "quantity"
]


def load_data(filename):
    products = []

    try:
        with open(filename, "r", encoding="utf-8", newline="") as file:
            reader = csv.DictReader(file)

            if reader.fieldnames != FIELDNAMES:
                show_message("CSV-filen har fel kolumner.", bcolors.RED)
                return products

            for row in reader:
                try:
                    product = {
                        "id": int(row["id"]),
                        "name": row["name"].strip(),
                        "category": row["category"].strip(),
                        "color": row["color"].strip(),
                        "size": row["size"].strip(),
                        "desc": row["desc"].strip(),
                        "price": float(str(row["price"]).replace(",", ".")),
                        "quantity": int(row["quantity"])
                    }

                    text_ok = (
                        product["name"] != ""
                        and product["category"] != ""
                        and product["color"] != ""
                        and product["size"] != ""
                        and product["desc"] != ""
                    )

                    if product["id"] >= 0 and product["price"] >= 0 and product["quantity"] >= 0 and text_ok:
                        products.append(product)
                    else:
                        print(color_text("En ogiltig rad hoppades över.", bcolors.YELLOW))

                except (ValueError, KeyError):
                    print(color_text("En felaktig rad hoppades över.", bcolors.YELLOW))

    except FileNotFoundError:
        print(color_text("Hittade ingen CSV-fil. En ny skapas när du sparar.", bcolors.YELLOW))

    except OSError as error:
        show_message(f"Kunde inte läsa filen: {error}", bcolors.RED)

    return products


def save_data(filename, products):
    try:
        with open(filename, "w", encoding="utf-8", newline="") as file:
            writer = csv.DictWriter(file, fieldnames=FIELDNAMES)
            writer.writeheader()
            writer.writerows(products)
        return True

    except OSError as error:
        show_message(f"Kunde inte spara filen: {error}", bcolors.RED)
        return False