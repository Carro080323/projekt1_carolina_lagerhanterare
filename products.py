"""
Funktioner för att visa, lägga till, ändra, ta bort, söka och se statistik.

__author__ = "Carolina Hedberg"
__version__ = "1.0.3"
__email__ = "carolina.hedberg@elev.ga.dbgy.se"
"""

import curses

from bcolors import bcolors
from helpers import (
    clear_screen, color_text, format_currency, get_float,
    get_integer, get_text, shorten_text, show_header, show_message
)


def find_product(product_id, products):
    for product in products:
        if product["id"] == product_id:
            return product
    return None


def view_inventory(products):
    header = (
        f"{'ID':<5}{'NAMN':<20}{'BESKRIVNING':<32}"
        f"{'KATEGORI':<15}{'FÄRG':<11}{'STORLEK':<9}"
        f"{'PRIS':<13}{'ANTAL':<7}"
    )
    lines = [header, "-" * len(header)]

    for product in products:
        line = (
            f"{product['id']:<5}"
            f"{shorten_text(product['name'], 18):<20}"
            f"{shorten_text(product['desc'], 30):<32}"
            f"{shorten_text(product['category'], 13):<15}"
            f"{shorten_text(product['color'], 9):<11}"
            f"{shorten_text(product['size'], 7):<9}"
            f"{format_currency(product['price']):<13}"
            f"{product['quantity']:<7}"
        )
        lines.append(line)

    return "\n".join(lines)


def product_browser(main_window, products):
    curses.curs_set(0)
    curses.start_color()
    curses.use_default_colors()
    main_window.keypad(True)

    curses.init_pair(1, curses.COLOR_BLACK, curses.COLOR_WHITE)
    curses.init_pair(2, curses.COLOR_CYAN, -1)
    curses.init_pair(3, curses.COLOR_YELLOW, -1)
    curses.init_pair(4, curses.COLOR_GREEN, -1)

    selected_row = 0
    typed_id = ""
    scroll = 0

    while True:
        main_window.clear()
        height, width = main_window.getmaxyx()

        main_window.addstr(1, 2, "ALLA PRODUKTER", curses.color_pair(2) | curses.A_BOLD)
        main_window.addstr(3, 2, "Pilar/W/S = flytta | Skriv ID = välj produkt", curses.color_pair(3))
        main_window.addstr(4, 2, "Enter = visa detaljer | Q = tillbaka till huvudmenyn", curses.color_pair(3))

        header = (
            f"{'ID':<5}{'NAMN':<20}{'BESKRIVNING':<32}"
            f"{'KATEGORI':<15}{'FÄRG':<11}{'STORLEK':<9}"
            f"{'PRIS':<13}{'ANTAL':<7}"
        )
        main_window.addstr(6, 2, header[:max(0, width - 4)])
        main_window.addstr(7, 2, "-" * min(len(header), max(0, width - 4)))

        visible_rows = max(1, height - 12)
        if selected_row < scroll:
            scroll = selected_row
        elif selected_row >= scroll + visible_rows:
            scroll = selected_row - visible_rows + 1

        for index, product in enumerate(products):
            display_row = index - scroll
            y = 8 + display_row

            if display_row < 0 or display_row >= visible_rows:
                continue

            line = (
                f"{product['id']:<5}"
                f"{shorten_text(product['name'], 18):<20}"
                f"{shorten_text(product['desc'], 30):<32}"
                f"{shorten_text(product['category'], 13):<15}"
                f"{shorten_text(product['color'], 9):<11}"
                f"{shorten_text(product['size'], 7):<9}"
                f"{format_currency(product['price']):<13}"
                f"{product['quantity']:<7}"
            )

            color = curses.color_pair(1) | curses.A_BOLD if index == selected_row else curses.color_pair(2)
            main_window.addstr(y, 2, line[:max(0, width - 4)], color)

        main_window.addstr(height - 3, 2, f"Produkt-ID: {typed_id} (Q = huvudmenyn)"[:max(0, width - 4)], curses.color_pair(4))

        main_window.refresh()
        key = main_window.getch()

        if key in (curses.KEY_UP, ord("w"), ord("W")):
            selected_row = (selected_row - 1) % len(products)
            typed_id = ""
        elif key in (curses.KEY_DOWN, ord("s"), ord("S")):
            selected_row = (selected_row + 1) % len(products)
            typed_id = ""
        elif key in (curses.KEY_BACKSPACE, 8, 127):
            typed_id = typed_id[:-1]
        elif key in (ord("q"), ord("Q")):
            return None
        elif key in (curses.KEY_ENTER, 10, 13):
            if typed_id != "":
                product = find_product(int(typed_id), products)
                if product is not None:
                    return product["id"]
                typed_id = ""
                main_window.addstr(height - 2, 2, "Finns inget sådant ID. Försök igen eller tryck Q.", curses.color_pair(3))
                main_window.refresh()
                curses.napms(900)
            else:
                return products[selected_row]["id"]
        elif ord("0") <= key <= ord("9"):
            typed_id += chr(key)


def show_product_details(product):
    clear_screen()
    show_header("PRODUKTINFORMATION")

    print(color_text(f"Produkt-ID: {product['id']}\n", bcolors.CYAN))
    print(f"Namn:        {product['name']}")
    print(f"Kategori:    {product['category']}")
    print(f"Färg:        {product['color']}")
    print(f"Storlek:     {product['size']}")
    print(f"Beskrivning: {product['desc']}")
    print(f"Pris:        {format_currency(product['price'])}")
    print(f"Lagersaldo:  {product['quantity']} st")


def list_products(products):
    if not products:
        clear_screen()
        show_header("ALLA PRODUKTER")
        show_message("Lagret är tomt.", bcolors.YELLOW)
        return False

    while True:
        chosen_id = curses.wrapper(product_browser, products)
        if chosen_id is None:
            return False

        product = find_product(chosen_id, products)
        if product is None:
            continue

        show_product_details(product)

        while True:
            choice = input(color_text("\nEnter = listan | Q = huvudmenyn: ", bcolors.YELLOW)).strip().lower()
            if choice == "":
                break
            if choice == "q":
                return False
            show_message("Skriv bara Enter eller Q.", bcolors.RED)


def create_product(products):
    clear_screen()
    show_header("LÄGG TILL PRODUKT")

    if products:
        print(color_text(view_inventory(products), bcolors.CYAN))
        print()

    print("Fyll i uppgifterna (skriv Q när som helst för huvudmenyn).\n")

    name = get_text("Produktnamn (eller Q): ")
    if name is None:
        return False

    category = get_text("Kategori (eller Q): ")
    if category is None:
        return False

    color = get_text("Färg (eller Q): ")
    if color is None:
        return False

    size = get_text("Storlek (eller Q): ")
    if size is None:
        return False

    desc = get_text("Beskrivning (eller Q): ")
    if desc is None:
        return False

    price = get_float("Pris i kr (eller Q): ", minimum=0)
    if price is None:
        return False

    quantity = get_integer("Antal i lager (eller Q): ", minimum=0)
    if quantity is None:
        return False

    # Hitta högsta befintliga ID med en enkel loop
    highest_id = 0
    for product in products:
        if product["id"] > highest_id:
            highest_id = product["id"]
    new_id = highest_id + 1

    new_product = {
        "id": new_id,
        "name": name,
        "category": category,
        "color": color,
        "size": size,
        "desc": desc,
        "price": price,
        "quantity": quantity
    }

    products.append(new_product)
    show_message(f"'{name}' (ID {new_id}) har lagts till!", bcolors.GREEN)
    return True


def edit_product(products):
    clear_screen()
    show_header("ÄNDRA PRODUKT")

    if not products:
        show_message("Det finns inga produkter att ändra.", bcolors.YELLOW)
        return False

    print(color_text(view_inventory(products), bcolors.CYAN))
    print()

    product_id = get_integer("Vilket ID vill du ändra? (eller Q för huvudmenyn): ", minimum=0)
    if product_id is None:
        return False

    product = find_product(product_id, products)
    if product is None:
        show_message("Hittade ingen produkt med det ID:t.", bcolors.RED)
        return False

    print(color_text("\nTryck Enter för att behålla värdet, eller skriv Q för huvudmenyn.", bcolors.YELLOW))

    changed = False
    text_fields = [
        ("name", "Namn"),
        ("category", "Kategori"),
        ("color", "Färg"),
        ("size", "Storlek"),
        ("desc", "Beskrivning")
    ]

    for key_name, label in text_fields:
        new_val = input(f"Nuvarande {label.lower()} ({product[key_name]}): ").strip()
        if new_val.lower() == "q":
            show_message("Ändringen avbröts.", bcolors.YELLOW)
            return False
        if new_val != "":
            product[key_name] = new_val
            changed = True

    new_price = input(f"Nuvarande pris ({format_currency(product['price'])}): ").strip()
    if new_price.lower() == "q":
        show_message("Ändringen avbröts.", bcolors.YELLOW)
        return False
    if new_price != "":
        try:
            price_val = float(new_price.replace(",", "."))
            if price_val >= 0:
                product["price"] = price_val
                changed = True
            else:
                show_message("Priset får inte vara negativt.", bcolors.RED)
        except ValueError:
            show_message("Ogiltigt pris.", bcolors.RED)

    new_qty = input(f"Nuvarande antal ({product['quantity']}): ").strip()
    if new_qty.lower() == "q":
        show_message("Ändringen avbröts.", bcolors.YELLOW)
        return False
    if new_qty != "":
        try:
            qty_val = int(new_qty)
            if qty_val >= 0:
                product["quantity"] = qty_val
                changed = True
            else:
                show_message("Antalet får inte vara negativt.", bcolors.RED)
        except ValueError:
            show_message("Ogiltigt antal.", bcolors.RED)

    if changed:
        show_message("Produkten uppdaterades!", bcolors.GREEN)
        return True

    show_message("Inga ändringar gjordes.", bcolors.YELLOW)
    return False


def delete_product(products):
    clear_screen()
    show_header("TA BORT PRODUKT")

    if not products:
        show_message("Det finns inga produkter att ta bort.", bcolors.YELLOW)
        return False

    print(color_text(view_inventory(products), bcolors.CYAN))
    print()

    product_id = get_integer("Vilket ID vill du ta bort? (eller Q för huvudmenyn): ", minimum=0)
    if product_id is None:
        return False

    product = find_product(product_id, products)
    if product is None:
        show_message("Hittade ingen produkt med det ID:t.", bcolors.RED)
        return False

    print(f"\nProdukt:  {product['name']}")
    print(f"Kategori: {product['category']}")

    while True:
        answer = input(color_text("\nTa bort produkten? (J = ja, N/Q = avbryt): ", bcolors.YELLOW)).strip().lower()
        if answer == "j":
            products.remove(product)
            show_message("Produkten togs bort.", bcolors.GREEN)
            return True
        if answer in ("n", "q"):
            show_message("Borttagningen avbröts.", bcolors.YELLOW)
            return False
        show_message("Skriv J, N eller Q.", bcolors.RED)


def search_products(products):
    clear_screen()
    show_header("SÖK PRODUKT")

    query = get_text("Sök på namn, kategori eller färg (eller Q för huvudmenyn): ")
    if query is None:
        return False

    word = query.lower()
    matches = []
    for product in products:
        if word in product["name"].lower() or word in product["category"].lower() or word in product["color"].lower():
            matches.append(product)

    if not matches:
        show_message("Inga produkter hittades.", bcolors.YELLOW)
        return False

    print(color_text(f"\nHittade {len(matches)} produkt(er):", bcolors.GREEN))
    for product in matches:
        print(color_text(f"\nID {product['id']} - {product['name']}", bcolors.CYAN))
        print(f"Beskrivning: {shorten_text(product['desc'], 50)}")
        print(f"Kategori:    {product['category']}")
        print(f"Färg:        {product['color']}")
        print(f"Storlek:     {product['size']}")
        print(f"Pris:        {format_currency(product['price'])}")
        print(f"Antal:       {product['quantity']} st")
        print(color_text("-" * 45, bcolors.BLUE))

    return False


def show_statistics(products):
    clear_screen()
    show_header("LAGERSTATISTIK")

    if not products:
        show_message("Inga produkter att visa statistik för.", bcolors.YELLOW)
        return False

    total_quantity = 0
    total_value = 0.0
    most_expensive = products[0]
    most_stocked = products[0]
    low_stock = []

    for product in products:
        total_quantity += product["quantity"]
        total_value += product["price"] * product["quantity"]

        if product["price"] > most_expensive["price"]:
            most_expensive = product

        if product["quantity"] > most_stocked["quantity"]:
            most_stocked = product

        if product["quantity"] < 5:
            low_stock.append(product)

    print(color_text("ÖVERSIKT", bcolors.CYAN + bcolors.BOLD))
    print(f"Antal olika produkter: {len(products)}")
    print(f"Totalt antal varor:    {total_quantity}")
    print(f"Lagervärde:            {format_currency(total_value)}")

    print(color_text("\nHÖGSTA VÄRDEN", bcolors.CYAN + bcolors.BOLD))
    print(f"Dyraste produkt: {most_expensive['name']} ({format_currency(most_expensive['price'])})")
    print(f"Flest i lager:   {most_stocked['name']} ({most_stocked['quantity']} st)")

    print(color_text("\nLÅGT LAGERSALDO (< 5 st)", bcolors.YELLOW + bcolors.BOLD))
    if low_stock:
        for product in low_stock:
            print(color_text(f"{product['name']} - {product['quantity']} st kvar", bcolors.YELLOW))
    else:
        show_message("Alla produkter har minst 5 st i lager.", bcolors.GREEN)

    return False