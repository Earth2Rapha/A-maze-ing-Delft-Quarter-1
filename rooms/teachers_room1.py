"""Room Description:
- A tidy but eerie teacher's room with a desk, a folded note, and drawers.
- The note contains a riddle that, when solved, reveals a screwdriver.
- The screwdriver can be used later to open the vent in Classroom 2031.

Player Objectives:
- Read the note to reveal the riddle.
- Solve the riddle by answering correctly.
- Obtain the screwdriver.
- Unlock Classroom 2031 upon solving the riddle.
"""

from utils.room_state_manager import (
    set_room_locked,
    set_room_completed,
    set_room_visited,
)
from utils.utils import (
    get_state,
    have_item,
    add_item,
    clear_screen,
    handle_basic_help,
    handle_basic_commands,
)

from utils.score_manager import add_penalty

def enter_teachers_room1():
    """Enter Teachers Room 1 and handle all interactions within."""

    state = get_state()

    note_read = state["room_state"].setdefault("Teachers Room 1 Note Read", "False")
    riddle_solved = state["room_state"].setdefault("Teachers Room 1 Riddle Solved", "False")
    drawers_searched = state["room_state"].setdefault("Teachers Room 1 Drawers Searched", "False")

    set_room_visited("Teachers Room 1")
    clear_screen()

    # --- Intro Scene ---
    print("\nYou walk over to Teachers Room 1")
    print("There's a folded note on the desk and some drawers that might hold tools.")
    print("Type '?' to see what you can do here.")

    def handle_look():
        """Describe the room based on its state."""
        print("\nYou look around the teacher’s room:")
        print("The desk has a folded note." if note_read == "False" else "- The note lies unfolded on the desk.")
        print("Drawers beneath the desk seem promising." if drawers_searched == "False" else "- The drawers have already been searched.")
        print("Possible exits: corridor")

    def handle_help():
        """Show only commands that make sense based on state."""
        handle_basic_help()
        if riddle_solved == "False":
            if note_read == "False":
                print("- read note           : Read the folded note (contains a riddle).")
            else:
                print("- answer <word>       : Answer the riddle.")
        if drawers_searched == "False":
            print("- search drawers      : Look through the drawers.")
        print("- go corridor/back     : Leave to the corridor.")

    def handle_read():
        """Read the note to reveal the riddle."""
        nonlocal note_read
        if note_read == "True":
            print("You already unfolded the note.")
            return
        note_read = "True"
        state["room_state"]["Teachers Room 1 Note Read"] = "True"
        print("\nYou unfold the note and read:")
        print(
            '"I open no locks, yet I help things hold fast,\n'
            "I'm bent to your will, in a coil or a clasp.\n"
            'What am I? - R"'
        )
        print("Try: answer <your_guess>")

    def handle_answer(guess):
        """Attempt to answer the riddle."""
        nonlocal riddle_solved
        if riddle_solved == "True":
            print("You already solved the riddle — the screwdriver is yours.")
            return
        if guess == "screwdriver":
            riddle_solved = "True"
            state["room_state"]["Teachers Room 1 Riddle Solved"] = "True"
            print("✅ Correct! A loose floorboard shifts, revealing a small tool.")
            if not have_item("Small Screwdriver (Teachers Room 1)"):
                add_item("Small Screwdriver (Teachers Room 1)")
                print("Added to inventory: Small Screwdriver (Teachers Room 1)")
            set_room_locked("Classroom 2031", locked=False)
            print("🔓 A faint click echoes down the hall — Classroom 2031 is now unlocked!")
            set_room_completed("Teachers Room 1")
        else:
            print("❌ Not quite. Think of a tool used to open vents...")
            add_penalty(75, get_state())

    def handle_search_drawers():
        """Search the drawers for items."""
        nonlocal drawers_searched
        if drawers_searched == "True":
            print("You already searched the drawers; there's nothing else inside.")
            return
        drawers_searched = "True"
        state["room_state"]["Teachers Room 1 Drawers Searched"] = "True"
        print("You rummage through papers and pens — nothing useful this time.")

    def handle_go(destination):
        """Navigate to corridor and back

        Args:
            destination: The destination the player wants to go to.
        """
        if destination in ["corridor", "back"]:
            print("You leave Teachers Room 1 and step back into the corridor.")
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
        elif cmd in ("read note", "read paper", "read riddle"):
            handle_read()
        elif cmd.startswith("answer "):
            guess = cmd.split(" ", 1)[1].strip()
            handle_answer(guess)
        elif cmd in ("search drawers", "open drawers", "search drawer"):
            handle_search_drawers()
        elif cmd.startswith("go "):
            result = handle_go(cmd[3:].strip())
            if result:
                return result
        elif cmd in ("go corridor", "back", "leave"):
            return handle_go("corridor")
        else:
            print("❓ Unknown command. Type '?' to see available commands.")