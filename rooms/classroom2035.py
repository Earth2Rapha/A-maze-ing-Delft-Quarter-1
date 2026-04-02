"""Classroom 2035

In this classroom you can take a broom (for janitor)
as well as has a locked safe that requires a passcode.
To obtain the passcode, the player needs to follow a clue which is next to the safe.

Item Available:
    - "Lorax Minifigure (Classroom 2035)"
    - "Broom (Classroom 2035) (Classroom 2035)"
"""

from utils.room_state_manager import (
    set_room_visited,
    set_room_completed,
    get_room_completed,
)

from utils.utils import (
    handle_basic_help,
    handle_basic_commands,
    add_item,
    have_item,
    get_state,
)

from utils.score_manager import (
    add_penalty,
)

ITEM_NAME = "Lorax Minifigure (Classroom 2035)"


def handle_help():
    """Describes the interactions in this room."""
    handle_basic_help()

    if not have_item("Broom (Classroom 2035)") and not have_item(
        "Broom (Classroom 2035) (Given)"
    ):
        print("- take broom          : Take the broom.")
    if get_room_completed("Classroom 2035") and not have_item(ITEM_NAME) and not have_item("Lorax Minifigure (Classroom 2035) (Given)"):
        print("- take lorax minifigure            : Pick up the lorax from the safe")

    print("- go desk             : Go to the desk")


def handle_look():
    """Describes the surroundings in this room."""

    print("You look around the room, you see nothing particular.")

    if not have_item("Broom (Classroom 2035)") and not have_item(
        "Broom (Classroom 2035) (Given)"
    ):
        print("You see a broom in the corner of the room, and a desk.")
    else:
        print("There's nothing outstanding in this room, except the desk.")


def handle_pickup(item):
    """Handle item pickup actions inside the classroom.

    Args:
        item (str): The name of the item the player attempts to take.
    """
    if item == "broom":
        if have_item("Broom (Classroom 2035)") or have_item(
            "Broom (Classroom 2035) (Given)"
        ):
            print("You already have a broom.")
        else:
            add_item("Broom (Classroom 2035)")
            print("You pick up the broom.")

    elif item == "lorax minifigure":
        if have_item(ITEM_NAME):
            print("Lol, what? You already picked lorax up.")
        elif get_room_completed('Classroom 2035') and not have_item(ITEM_NAME) and not have_item("Lorax Minifigure (Classroom 2035) (Given)"):
            add_item(ITEM_NAME)
            print("You take the lorax minifigure.")
            print('You think to yourself "Could this possibly belong to the janitor?"')
        else:
            print("No such item here... yet (or you already have it)")

    else:
        print("Is that even an item?")


def handle_go(dest: str):
    """Handle player movement commands from inside the classroom.

    Args:
        dest (str): The destination entered after the 'go' command.

    Returns:
        str | None: The next room name if transitioning, otherwise None.
    """
    if dest == "back" or dest == "corridor":
        return "Corridor"
    elif dest == "desk":
        handle_desk()
    else:
        print("What?")


def handle_desk():
    """Handle interactions at the classroom desk."""

    if have_item(ITEM_NAME):
        print(
            "You come back to the desk, the note and the now opened safe are still visible."
        )
    else:
        print("You go to the desk.")
        print("You see one of the drawers open.")
        print("Inside, you notice a safe with a 6-digit code.")
        print(
            'And next to the safe theres a note that says "The safe combination was discussed in the previous project meeting!"'
        )

    if get_room_completed("Classroom 2035") and not have_item(ITEM_NAME) and not have_item("Lorax Minifigure (Classroom 2035) (Given)"):
        print(
            "You look at the open safe.\n"
            "Inside, theres still lorax and a note that says "
            "'Please dont lose it again!'"
        )

    if (
        not have_item(ITEM_NAME)
        and have_item("NDIwMjM0 (Project Room 3)")
        and not get_room_completed("Classroom 2035")
    ):
        print(
            'You look at the note that says "NDIwMjM0"\n'
            "You know that it's encoded in Base64..."
            "Maybe you could decode it by using a base64 decoder online?"
        )
        code = input("You try entering the 6-digit code: ")
        if code == "420234":
            set_room_completed("Classroom 2035")
            print("You hear a faint clicking noise and you open the safe with ease.")
            print("Inside, you find Lorax minifigure.")
            print('And you also find a note that says "Please dont lose it this time!"')
            print('Tip: You can enter "?" again to see possible new commands!')
        else:
            print("Nothing happens. You step away from the desk for now.")
            add_penalty(40, get_state())

    elif (
        not get_room_completed("Classroom 2035")
        and not have_item(ITEM_NAME)
        and not have_item("NDIwMjM0 (Project Room 3)")
    ):
        print("You should probably check out one of the project rooms.")


def enter_classroom2035():
    """Handle player interactions inside Classroom 2035.

    This function manages all possible actions, events, and dialogue
    that occur when the player enters classroom 2035.

    Returns:
        str: The name of the next room to transition to.
    """

    set_room_visited("Classroom 2035")

    print("\nYou step into classroom2035.")
    print("The room is completely empty.")

    # ====== MAIN INTERACTION LOOP ======
    while True:
        if get_state().get("is_paused", False):
            return get_state().get("current_room", "Corridor")

        command = input("\n> ").strip().lower()

        if handle_basic_commands(command, handle_look, handle_help):
            continue

        elif command.startswith("go "):
            dest = command[3:].strip()
            res = handle_go(dest)
            if res:
                return res

        elif command.startswith("take "):
            item = command[5:].strip()
            handle_pickup(item)

        else:
            print("❓ Unknown command. Type '?' to see available commands.")