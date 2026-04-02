"""Corridor Room

Player is able to choose from a list of rooms to enter next.
"""

from utils.utils import (
    get_state,
    handle_basic_commands,
    clear_screen,
)


def _emoji_for_room(room_name: str) -> str:
    """Return an emoji representing the room status.

    Status flags in DEFAULT_STATUS are a list of booleans. Interpretation:
      [visited, locked, completed]

    Mapping requested:
      - locked -> 🔒
      - not visited and not locked -> 🚪 (open lock)
      - visited and not completed -> ⏳ (hourglass)
      - visited and completed -> ✅ (green check)
    """
    rooms_data = get_state().get("rooms_data", {})
    visited, locked, completed = rooms_data.get(room_name, [False, False, False])
    if locked:
        return "🔒"
    if not visited and not locked:
        return "🚪"
    if visited and not completed:
        return "⏳"
    if visited and completed:
        return "✅"
    # Fallback
    return "❔"


def _emoji_priority(room_name: str) -> int:
    """Return a numeric priority for sorting rooms by status.

    Lower numbers sort earlier. Priority order requested:
      0: locked (🔒)
      1: not visited & not locked (🚪)
      2: visited & not completed (⏳)
      3: visited & completed (✅)
    """
    emoji = _emoji_for_room(room_name)
    mapping = {
        "⏳": 0,
        "🚪": 1,
        "🔒": 2,
        "✅": 3,
    }
    return mapping.get(emoji, 99)


def handle_help():
    """Display help information for the corridor."""

    print(
        "\nAvailable commands:\n"
        "- look around         : Examine the room and its contents.\n"
        "- ? / help            : Show this help message.\n"
        "- pause               : Pause and save the game\n"
        "- inventory / inv     : Check your inventory.\n"
        "- quit                : Quit the game entirely.\n"
        "- go <room_name>      : Move to a specified room (e.g., 'go Lab 2003').\n"
        "- scoreboard          : Show the scoreboard.\n"
    )


def handle_go(destination: str) -> str | None:
    """Handle movement between rooms.

    Args:
        destination (str): The room to move to.

    Returns:
        str | None: The next room to enter or None if the move is invalid.
    """

    rooms_data = get_state().get("rooms_data", {})
    if destination in rooms_data:
        # Check if room is locked
        locked = rooms_data.get(destination, [False, False, False])[1]
        if locked:
            print(f"🔒 The door to {destination} is locked.")
            return None
        print(f"🚪 You open the door and step into {destination}.")
        return destination
    print(f"❌ You can't go to '{destination}' from here.")
    return None


def handle_look():
    """Handle the 'look around' command.

    Args:
        available_rooms (list): List of accessible rooms from the corridor.
        state (dict): The current game state.
    """

    room_lines = []
    rooms_data = get_state().get("rooms_data", {})

    sorted_rooms = sorted(rooms_data.keys(), key=_emoji_priority)
    for room in sorted_rooms:
        emoji = _emoji_for_room(room)
        room_lines.append(f"{emoji} {room}")

    print(
        "\n👀 You look around the corridor.\n"
        "Students and teachers are walking in both directions along the corridor. "
        "You see several labeled doors.\n"
        "\n\nFrom here, you can enter the following rooms:\n- "
        + "\n- ".join(room_lines)
    )


def choose_next_room(choices):
    """Prompt the player to choose the next room to enter.

    Displays a numbered list of available room choices and lets the player
    select one by entering the corresponding number.

    Args:
        choices (list[str]): A list of available room names.

    Returns:
        str | None: The name of the selected room, or None if the input is invalid.
    """

    # Filter out locked rooms so players cannot choose them from the menu
    rooms_data = get_state().get("rooms_data", {})
    choices_list = [
        r for r in choices if not rooms_data.get(r, [False, False, False])[1]
    ]
    choices_list.sort(key=_emoji_priority)

    print("\n🔀 Choose a door:")
    for i, room in enumerate(choices_list, start=1):
        emoji = _emoji_for_room(room)
        print(f"{i}. {emoji} {room}")
    choice = input("Enter the number of your choice: ")

    try:
        index = int(choice) - 1
        if 0 <= index < len(choices_list):
            clear_screen()  # ✅ Clear screen before entering the selected room
            return choices_list[index]
        else:
            print("Invalid choice.")
            return None
    except ValueError:
        print("Invalid input.")
        return None


def enter_corridor() -> str:
    """Handle player interactions within the Corridor.

    Returns:
        str: The name of the next room to enter.
    """

    print(
        "\n🚶 You are standing in the school's main corridor.\n"
        "You see a long corridor with many doors and glass walls on both side. "
        "Behind these doors are rooms, waiting to be explored."
    )

    # --- Main corridor command loop ---
    while True:
        if (get_state().get('is_paused', False)):
            return get_state().get('current_room', 'Corridor')
        
        command = input("\n> ").strip().lower()

        if handle_basic_commands(command, handle_look, handle_help):
            continue

        elif command == "go":
            rooms_data = get_state().get("rooms_data", {})
            if result := choose_next_room(rooms_data.keys()):
                return result

        elif command.startswith("go "):
            room = command[3:].strip().title()
            if result := handle_go(room):
                clear_screen()
                return result

        else:
            print("❓ Unknown command. Type '?' or 'help' to see available commands.")
