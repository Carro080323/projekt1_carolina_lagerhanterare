"""
Enkla hjälpfunktioner för skärm, text och inmatning.

__author__ = "Carolina Hedberg"
__version__ = "1.0.3"
__email__ = "carolina.hedberg@elev.ga.dbgy.se"
"""

import os

from bcolors import bcolors


def color_text(text, color):
    return color + str(text) + bcolors.DEFAULT


def clear_screen():
    if os.name == "nt":
        os.system("cls")
    else:
        os.system("clear")


def show_header(title):
    print(color_text("=" * 55, bcolors.PURPLE))
    print(color_text("                ZARA", bcolors.PURPLE + bcolors.BOLD))
    print(color_text("          INVENTORY MANAGER", bcolors.PURPLE))
    print(color_text("=" * 55, bcolors.PURPLE))
    print()
    print(color_text(title, bcolors.BLUE + bcolors.BOLD))
    print(color_text("-" * 55, bcolors.BLUE))
    print()


def show_message(message, color):
    print()
    print(color_text(message, color))
    print()


def get_text(prompt):
    while True:
        value = input(prompt).strip()

        if value.lower() == "q":
            return None

        if value != "":
            return value

        show_message("Skriv något (eller Q för huvudmenyn).", bcolors.RED)


def get_float(prompt, minimum=0):
    while True:
        raw = input(prompt).strip()

        if raw.lower() == "q":
            return None

        try:
            value = float(raw.replace(",", "."))
            if value >= minimum:
                return value
            show_message(f"Skriv ett tal som är minst {minimum}.", bcolors.RED)
        except ValueError:
            show_message("Skriv ett giltigt tal (eller Q för huvudmenyn).", bcolors.RED)


def get_integer(prompt, minimum=0):
    while True:
        raw = input(prompt).strip()

        if raw.lower() == "q":
            return None

        try:
            value = int(raw)
            if value >= minimum:
                return value
            show_message(f"Skriv ett heltal som är minst {minimum}.", bcolors.RED)
        except ValueError:
            show_message("Skriv ett giltigt heltal (eller Q för huvudmenyn).", bcolors.RED)


def format_currency(value):
    return f"{value:.2f} kr".replace(".", ",")


def shorten_text(text, max_length=30):
    if len(text) > max_length:
        return text[:max_length - 3] + "..."
    return text