"""
Startfilen som kopplar ihop meny, produkter och CSV-lagring.

__author__ = "Carolina Hedberg"
__version__ = "1.0.2"
__email__ = "carolina.hedberg@elev.ga.dbgy.se"
"""

import curses

from bcolors import bcolors
from helpers import clear_screen, color_text, show_message
from menu import select_menu
from products import (
    create_product,
    delete_product,
    edit_product,
    list_products,
    search_products,
    show_statistics
)
from storage import DATABASE_FILE, load_data, save_data


def ask_loop(action_function, products, save_on_change=False):
    while True:
        changed = action_function(products)

        if save_on_change and changed:
            save_data(DATABASE_FILE, products)

        print(color_text("\nVad vill du göra nu?", bcolors.YELLOW))
        print("1. Fortsätta med samma sak")
        print("2 / Q. Gå tillbaka till huvudmenyn")

        while True:
            choice = input("Välj 1, 2 eller Q: ").strip().lower()

            if choice == "1":
                break
            if choice in ("2", "q"):
                return

            show_message("Skriv 1, 2 eller Q.", bcolors.RED)


def main():
    products = load_data(DATABASE_FILE)

    while True:
        choice = curses.wrapper(select_menu)
        clear_screen()

        if choice == "1":
            list_products(products)
        elif choice == "2":
            ask_loop(create_product, products, save_on_change=True)
        elif choice == "3":
            ask_loop(edit_product, products, save_on_change=True)
        elif choice == "4":
            ask_loop(delete_product, products, save_on_change=True)
        elif choice == "5":
            ask_loop(search_products, products, save_on_change=False)
        elif choice == "6":
            ask_loop(show_statistics, products, save_on_change=False)
        elif choice == "7":
            if save_data(DATABASE_FILE, products):
                show_message(
                    "Databasen har sparats. Programmet avslutas.",
                    bcolors.GREEN
                )
            break


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        clear_screen()
        print(color_text(
            "Programmet avbröts av användaren.",
            bcolors.YELLOW
        ))