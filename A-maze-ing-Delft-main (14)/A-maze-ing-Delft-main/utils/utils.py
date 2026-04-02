"""Utility functions for room management and player interactions."""

import os
import sys
from utils.database import (
    update_profile_data,
)

from utils.score_manager import handle_scoreboard, handle_status, save_score

ITEMS = {
    "Items": [
        "Small Screwdriver (Teachers Room 1)",
        "Lorax Minifigure (Classroom 2035)",
        "Lorax Minifigure (Classroom 2035) (Given)",
        "Broom (Classroom 2035)",
        "Broom (Classroom 2035) (Given)",
        "Caution Sign (Project Room 3)",
        "Caution Sign (Project Room 3) (Given)",
        "USB Stick (Classroom 2015)",
        "Vent Passage Key (Classroom 2031)",
    ],
    "Codes": ["2450 (Classroom 2015)", "eq666 (Lab 2001)", "NDIwMjM0 (Project Room 3)"],
    "Final Room Code": [
        "5 _ _ _ _ (Project Room 2)",
        "_ 0 _ _ _ (Lab 2003)",
        "_ _ 9 _ _ (Project Room 1)",
        "_ _ _ 9 _ (Equinox Room)",
        "_ _ _ _ 6 (Storage Room)",
    ],
}

state = {
    "profile_id": None,
    "current_room": "Corridor",
    "start_time": None,
    "inventory": [],
    "rooms_data": {},
    "room_state": {},
    "penalty": 0,
    "is_paused": False,
}


def get_state():
    """Get the current game state.

    Returns:
        dict: The current game state.
    """
    return state


def save_game():
    """Save the current game state to the database."""
    update_profile_data(state)


def clear_screen():
    """Clear the screen when needed."""

    if os.getenv("PYCHARM_HOSTED"):
        print("\n" * 50)  # fallback for PyCharm
    else:
        os.system("cls" if os.name == "nt" else "clear")


def handle_pause():
    """Pause the game session.

    This is a placeholder for pause logic.
    This will be expanded to freeze game state or display a pause menu.
    """

    print("\n⏸️ Game paused. Your progress has been saved.\n")
    save_game()
    save_score(state)
    state["is_paused"] = True


def handle_basic_help():
    """Display a list of available basic player commands."""

    print(
        "\nAvailable commands:\n"
        "- look around         : Examine the room and its contents.\n"
        "- go corridor / back  : Leave the room and return to the corridor.\n"
        "- ? / help            : Show this help message.\n"
        "- inventory / inv     : Check your inventory.\n"
        "- pause               : Pause the game.\n"
        "- scoreboard          : Show the scoreboard.\n"
        "- status              : Show your current status.\n"
        "- quit                : Quit the game entirely."
    )


def handle_basic_inventory():
    """Display the player's current inventory."""
    if state["inventory"]:
        # Build a lookup from item -> category using the ITEMS mapping.
        item_to_category: dict[str, str] = {}
        for category, items in ITEMS.items():
            for it in items:
                item_to_category[it] = category

        # Group inventory items by category, preserve category order from ITEMS
        grouped: dict[str, list[str]] = {}
        other: list[str] = []
        for it in state["inventory"]:
            cat = item_to_category.get(it)
            if cat:
                grouped.setdefault(cat, []).append(it)
            else:
                other.append(it)

        print("\n🎒 Your inventory contains:")
        # Print known categories in the same order as in ITEMS
        for category in ITEMS.keys():
            vals = grouped.get(category)
            if vals:
                print(f"\n{category}:")
                for v in vals:
                    print(f"- {v}")

        # Print any uncategorized items under 'Other'
        if other:
            print("\nOther:")
            for v in other:
                print(f"- {v}")
    else:
        print("\n🎒 Your inventory is empty.")


def handle_basic_commands(
    command,
    handle_look,
    handle_help=handle_basic_help,
    handle_inventory=handle_basic_inventory,
):
    """Process basic player commands and trigger corresponding actions.

    Handles basic text commands like 'look around', '?', 'pause', and 'quit'.

    Args:
        command (str): The command input by the player.
        handle_look (function | None): A callback function to handle the 'look around' action.
        handle_help (function): A callback function to display help text.
        handle_inventory (function): A callback function to display the player's inventory.

    Returns:
        bool: True if the command was recognized and handled,
              as to avoid running the "else" part of the "if" statement in the separate room files.
    """

    if command == "look around" and handle_look:
        handle_look()
        return True

    elif command in ("?", "help"):
        handle_help()
        return True

    elif command == "pause":
        handle_pause()
        return True

    elif command in ("inventory", "inv"):
        handle_inventory()
        return True

    elif command == "scoreboard":
        handle_scoreboard()
        return True

    elif command == "status":
        handle_status(state)
        return True

    elif command == "quit":
        print(
            "👋 You drop your backpack, leave the maze behind, and step back into the real world."
        )
        sys.exit()
    return None


def have_item(item_name: str) -> bool:
    """Check if the player has a specific item in their inventory.

    Args:
        item_name (str): The name of the item to check.

    Returns:
        bool: True if the item is in the inventory, False otherwise.
    """
    return item_name in state["inventory"]


def add_item(item_name: str) -> bool:
    """Add an item to the player's inventory.

    Args:
        item_name (str): The name of the item to add.

    Returns:
        bool: True if the item was added, False if it was already present.
    """
    if item_name not in state["inventory"]:
        state["inventory"].append(item_name)
        return True
    return False


def remove_item(item_name: str) -> bool:
    """Remove an item from the player's inventory.

    Args:
        item_name (str): The name of the item to remove.

    Returns:
        bool: True if the item was removed, False if there was no item to remove.
    """
    if item_name in state["inventory"]:
        state["inventory"].remove(item_name)
        return True
    return False
