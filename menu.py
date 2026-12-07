"""
Huvudmeny med curses.

__author__ = "Carolina Hedberg"
__version__ = "1.0.3"
__email__ = "carolina.hedberg@elev.ga.dbgy.se"
"""

import curses


def select_menu(main_window):
    curses.curs_set(0)
    curses.start_color()
    curses.use_default_colors()
    main_window.keypad(True)

    curses.init_pair(1, curses.COLOR_BLACK, curses.COLOR_WHITE)
    curses.init_pair(2, curses.COLOR_MAGENTA, -1)
    curses.init_pair(3, curses.COLOR_CYAN, -1)
    curses.init_pair(4, curses.COLOR_GREEN, -1)
    curses.init_pair(5, curses.COLOR_RED, -1)
    curses.init_pair(6, curses.COLOR_YELLOW, -1)

    items = [
        ("1", "Visa och välj produkter"),
        ("2", "Lägg till produkt"),
        ("3", "Ändra produkt"),
        ("4", "Ta bort produkt"),
        ("5", "Sök efter produkt"),
        ("6", "Visa lagerstatistik"),
        ("7", "Avsluta programmet")
    ]

    selected_row = 0

    while True:
        main_window.clear()
        height, width = main_window.getmaxyx()

        title = "ZARA INVENTORY MANAGER"
        subtitle = "LAGERHANTERING"

        main_window.addstr(2, max(0, (width - len(title)) // 2), title, curses.color_pair(2) | curses.A_BOLD)
        main_window.addstr(4, max(0, (width - len(subtitle)) // 2), subtitle, curses.color_pair(3))

        for index, (key_num, label) in enumerate(items):
            y = 7 + index
            x = max(0, (width - 35) // 2)

            if y >= height - 3:
                break

            line = f"  [{key_num}]  {label}"

            if index == selected_row:
                color = curses.color_pair(1) | curses.A_BOLD
            elif key_num == "2":
                color = curses.color_pair(4)
            elif key_num == "4":
                color = curses.color_pair(5)
            elif key_num == "7":
                color = curses.color_pair(2)
            else:
                color = curses.color_pair(3)

            main_window.addstr(y, x, line, color)

        help_text = "Pilar/W/S = flytta | 1-7 eller Enter = välj | Q = avsluta"
        main_window.addstr(height - 2, max(0, (width - len(help_text)) // 2), help_text[:max(0, width - 1)], curses.color_pair(6))

        main_window.refresh()
        key = main_window.getch()

        if key in (curses.KEY_UP, ord("w"), ord("W")):
            selected_row = (selected_row - 1) % len(items)
        elif key in (curses.KEY_DOWN, ord("s"), ord("S")):
            selected_row = (selected_row + 1) % len(items)
        elif ord("1") <= key <= ord("7"):
            return chr(key)
        elif key in (ord("q"), ord("Q")):
            return "7"
        elif key in (curses.KEY_ENTER, 10, 13):
            return items[selected_row][0]