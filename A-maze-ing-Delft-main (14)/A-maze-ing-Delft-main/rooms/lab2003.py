"""Lab 2003

A random lab room with a puzzle to solve.
Player will have to choose the correct resistor based on the SMD code.

Available Items:
    - _ 0 _ _ _ (Lab 2003)
"""

from utils.room_state_manager import (
    set_room_visited,
    set_room_completed,
)

from utils.utils import (
    handle_basic_help,
    handle_basic_commands,
    add_item,
    have_item,
    get_state,
)

from utils.score_manager import add_penalty


def handle_look():
    """Look around the room and gather information."""

    if have_item("_ 0 _ _ _ (Lab 2003)"):
        print("\nThe lab is quiet now.")
        print("The student you helped is busy working on the pick & place machine.")
        return

    print(
        "\nYou see a student trying to work on a pick & place machine."
        "\nYou walk over to the student and see there are many SMD components scattered around."
        "\nThe student looks frustrated. Asking you for help."
        "\nCan you help me find the resistor I need?"
        "\n\n You check the table, and see 5 different resistors, labeled with:"
        "\n222, 221, 103, 223, 220."
        "\nThe student need a 220 Ohm resistor."
    )


def handle_help():
    """Display help information for the player."""

    handle_basic_help()
    if have_item("_ 0 _ _ _ (Lab 2003)"):
        return

    print(
        "- give <item>        : Give an item to the student.\n"
        "- hint               : Get a hint for the resistor puzzle."
    )


def handle_go(destination: str) -> str | None:
    """Handle movement between rooms.

    Args:
        destination (str): The room to move to.

    Returns:
        str | None: The next room to enter or None if the move is invalid.
    """

    if destination in ["corridor", "back"]:
        print("🚪 You open the door and step back into the corridor.")
        return "Corridor"
    else:
        print(f"❌ You can't go to '{destination}' from here.")
        return None


def enter_lab2003() -> str:
    """Enter Lab 2003.

    Returns:
        str: The next room to enter.
    """

    set_room_visited("Lab 2003")

    print(
        "\n🏫 You enter Lab 2003, a room filled with electronic components and tools."
        "\nA student is working on a pick & place machine but seems to be struggling."
    )

    while True:
        if get_state().get("is_paused", False):
            return get_state().get("current_room", "Corridor")

        command = input("\n> ").strip().lower()

        if handle_basic_commands(command, handle_look, handle_help):
            continue

        elif command.startswith("give ") and not have_item("_ 0 _ _ _ (Lab 2003)"):
            item = command.split(" ", 1)[1]
            if item == "221":
                set_room_completed("Lab 2003")
                print(
                    "✅ You give the 221 resistor to the student and they appreciate your help."
                )
                print("The student gave you a number code: _ 0 _ _ _")
                add_item("_ 0 _ _ _ (Lab 2003)")
            else:
                print(
                    f"❌ The student says they don't need a '{item}' resistor. "
                    "They need a 220 Ohm resistor.\n"
                    "You feel a bit bad for giving the wrong component.\n"
                    "You decide to be more careful next time."
                )
                add_penalty(75, get_state())

        elif command.startswith("go "):
            destination = command.split(" ", 1)[1]
            if dest := handle_go(destination):
                return dest

        elif command == "hint":
            print("💡 Hint: The last digit of a SMD resistor code is the multiplier.")

        else:
            print("❌ Invalid command. Type 'help' or '?' for a list of commands.")
