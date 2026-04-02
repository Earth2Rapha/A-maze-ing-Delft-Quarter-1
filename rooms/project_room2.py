"""Project Room 2

Room Description:
- A dimly lit project lab filled with blueprints and scattered papers.
- A folded note under some documents reveals the final code.

Player Objectives:
- Examine the room and find the note.
- Read the note to reveal the final code.
- Record (take) the code to complete the trail.
- Return to the corridor once finished.
"""

from utils.room_state_manager import (
    set_room_completed,
    set_room_visited,
)

from utils.utils import (
    get_state,
    add_item,
    clear_screen,
    handle_basic_help,
    handle_basic_commands,
)


def enter_project_room2():
    """Enter Project Room 2 and handle all interactions within."""

    state = get_state()
    code_taken = state["room_state"].setdefault("Project Room 2 Code Taken", "False")

    set_room_visited("Project Room 2")
    clear_screen()

    # --- Intro Scene ---
    print("\n🔬 Project Room 2")
    if code_taken == "True":
        print("You find yourself in Project Room 2 again...")
        print("The room is quiet. The final code is already recorded — nothing left to do here.")
        print("- Possible exits: corridor")
        return "Corridor"
    else:
        print("You pull yourself out of the vent into a dimly lit project lab.")
        print("Blueprints and papers are scattered across the tables.")
        print("Type '?' to see what you can do here.")

    # --- Internal Helper Functions ---

    def handle_look():
        """Describe the room based on current state."""
        clue_revealed = state["room_state"].setdefault("Project Room 2 Clue Revealed", "False")
        print("\nYou scan the room carefully.")
        if clue_revealed == "False":
            print("A note peeks out from beneath a pile of blueprints on the desk.")
        else:
            print("The desk is tidier now — the note’s message is already revealed.")
        print("- Possible exits: corridor")

    def handle_help():
        """Show only relevant commands based on the player’s progress."""
        code_taken = state["room_state"].setdefault("Project Room 2 Code Taken", "False")
        clue_revealed = state["room_state"].setdefault("Project Room 2 Clue Revealed", "False")
        handle_basic_help()
        if clue_revealed == "False":
            print("- read note/paper     : Examine the note hidden under the blueprints.")
        elif code_taken == "False":
            print("- take code           : Record the final code into your notes.")

    def handle_read(item):
        """Read the note to reveal the final code."""
        clue_revealed = state["room_state"].setdefault("Project Room 2 Clue Revealed", "False")
        if item not in ("note", "paper", "blueprint"):
            print("❌ There’s nothing to read there.")
            return
        if clue_revealed == "True":
            print("You’ve already read the note. The final code is clear in your mind.")
            return
        clue_revealed = "True"
        state["room_state"]["Project Room 2 Clue Revealed"] = "True"
        print("\nYou unfold the note carefully. It reads:")
        print("'Final Code: 5 _ _ _ _'")
        print("You might want to take note of it.")

    def handle_take(item):
        """Take the final code.

        Args:
            item: The object the player needs to take
        """
        code_taken = state["room_state"].setdefault("Project Room 2 Code Taken", "False")
        clue_revealed = state["room_state"].setdefault("Project Room 2 Clue Revealed", "False")
        if item not in ("code", "clue", "note"):
            print("❌ You can’t take that.")
            return
        if clue_revealed == "False":
            print("You haven’t read the note yet. Try reading it first.")
            return
        if code_taken == "True":
            print("You already took the final code.")
            return

        final_code = "5 _ _ _ _ (Project Room 2)"
        add_item(final_code)
        code_taken = "True"
        state["room_state"]["Project Room 2 Code Taken"] = "True"
        set_room_completed("Project Room 2")
        print(f"✅ You write down the final code: '{final_code}'.")
        print("The project trail is complete. Nice work!")

    def handle_go(destination):
        """Handle the players movement between areas.

        Args:
            destination: The destination to go to ('corridor' or 'back')
        """
        if destination in ["corridor", "back"]:
            print("You leave Project Room 2 and return to the corridor.")
            return "Corridor"
        else:
            print(f"❌ You can't go to '{destination}' from here.")
            return None

    # --- Command Loop ---
    while True:
        if (get_state().get('is_paused', False)):
            return get_state().get('current_room', 'Corridor')
        
        cmd = input("\n> ").strip().lower()

        if handle_basic_commands(cmd, handle_look, handle_help):
            continue

        if cmd in ("look around", "look room", "examine room"):
            handle_look()
        elif cmd in ("read note", "read paper", "read blueprint", "inspect note", "inspect paper"):
            handle_read("note")
        elif cmd in ("take code", "take clue", "take note"):
            handle_take("code")
        elif cmd.startswith("go "):
            result = handle_go(cmd[3:].strip())
            if result:
                return result
        elif cmd in ("go corridor", "back", "leave", "exit"):
            return handle_go("corridor")
        else:
            print("❓ Unknown command. Type '?' to see available commands.")