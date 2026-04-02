"""Project Room 3

This room contains a cryptic clue displayed on a large TV screen and a caution sign.
The text on the TV provides a hint related to Base64 encoding — a reference for
the player to decode and uncover the passcode for another puzzle.

Items Involved:
    - "Caution Sign (Project Room 3)"
    - (Hidden clue: 'NDIwMjM0' → Base64 for 420234)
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

from utils.room_state_manager import (
    get_room_visited,
)


def enter_project_room_3():
    """Handle player interactions inside Project Room 3.

    This function manages all events, interactions, and dialogue
    that occur when the player enters the project room.

    Returns:
        str: The name of the next room to transition to (e.g., "corridor").
    """
    print("You enter the project room.")
    print("You don't see anything outstanding, besides the text on the large TV.")


    set_room_visited("Project Room 3")

    # --- Command handlers ---

    def handle_look():
        """Describe the room and give clues."""
        print("\nYou scan the room.")
        print("You see a strange string of characters on the TV")
        print('It says: "NDIwMjM0"')
        print(
            "Theres also a note that says "
            '"Remember how base64 can be used to convert images into text? How cool is that!?'
        )

        if not have_item("Caution Sign (Project Room 3)") and not have_item("Caution Sign (Project Room 3) (Given)"):
            print("You also see a caution sign, warning you about the floor being wet.")
        print("- Possible exits: corridor")

    def handle_help():
        handle_basic_help()

        if not have_item("Caution Sign (Project Room 3)") and not have_item("Caution Sign (Project Room 3) (Given)"):
            print("- take caution sign   : Take the caution sign")
        if not have_item("NDIwMjM0 (Project Room 3)"):
            print("- take note           : Take note of the code you see on the screen.")

    def handle_pickup(item: str):
        """Handle item pickup actions in the project room.

        Args:
            item (str): The item the player attempts to take.
        """
        if item == "caution sign":
            if have_item("Caution Sign (Project Room 3)") or have_item("Caution Sign (Project Room 3) (Given)"):
                print("Caution Sign already acquired :/")
            else:
                add_item("Caution Sign (Project Room 3)")
                print("You pick up the caution sign.")
        elif item == "note":
            if have_item("NDIwMjM0 (Project Room 3)"):
                print("You already have this code noted down.")
            else:
                add_item("NDIwMjM0 (Project Room 3)")
                print("You note down the weird code you see on the screen.")
                if (get_room_visited("Classroom 2035")):
                    print("You have a feeling that it might be related to that safe in Classroom 2035...")
        else:
            print("What's that?")
            
        if have_item("Caution Sign (Project Room 3)") and have_item("NDIwMjM0 (Project Room 3)"):
            set_room_completed("Project Room 3")

    def handle_go(destination: str):
        """Handle player movement commands from inside the project room.

        Args:
            destination (str): The destination entered after the 'go' command.

        Returns:
            str | None: The next room name if transitioning, otherwise None.
        """
        if destination in ["corridor", "back"]:
            print("You step away from the lively room and return to the corridor.")
            return "Corridor"
        else:
            print(f"❌ You can't go to '{destination}' from here.")
            return None

    # ====== MAIN INTERACTION LOOP ======
    while True:
        if (get_state().get('is_paused', False)):
            return get_state().get('current_room', 'Corridor')
        
        command = input("\n> ").strip().lower()

        if handle_basic_commands(command, handle_look, handle_help):
            continue

        elif command.startswith("go "):
            destination = command[3:].strip()
            result = handle_go(destination)
            if result:
                return result

        elif command.startswith("take "):
            item = command[5:].strip()
            handle_pickup(item)

        else:
            print("❓ Unknown command. Type '?' to see available commands.")
