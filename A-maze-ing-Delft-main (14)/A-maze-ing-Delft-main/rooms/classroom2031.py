"""Classroom 2031

Room Description:
- Dusty desks sit in rows.
- A rattling air vent on the wall draws the player's attention.

Player Objectives:
- Inspect the vent to discover it can be opened.
- Open the vent using a Small Screwdriver from Teachers Room 1.
- Crawl through the vent to reach Project Room 2.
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
    handle_basic_help,
    handle_basic_commands,
)


def enter_classroom2031():
    """Enter Classroom 2031 and handle all player interactions within the room."""

    state = get_state()

    # Initialize Room State
    state["room_state"].setdefault("Classroom 2031 Vent Inspected", "False")
    state["room_state"].setdefault("Classroom 2031 Vent Opened", "False")

    # If vent puzzle already solved
    if state["room_state"]["Classroom 2031 Vent Opened"] == "True" and have_item("Vent Passage Key (Classroom 2031)"):
        print("\n🏫 You enter Classroom 2031 again.")
        print("The vent is open and you already crawled through. There's nothing else here.")
        print("- Possible exits: corridor")
        return "Corridor"

    set_room_visited("Classroom 2031")

    print("\n🏫 Classroom 2031")
    print("Dusty desks sit in rows. A rattling air vent on the wall draws your attention.")
    print("Type '?' to see what you can do here.")

    def handle_look():
        """Handle the player's look command, describing the room and its items."""
        vent_inspected = state["room_state"]["Classroom 2031 Vent Inspected"]
        vent_opened = state["room_state"]["Classroom 2031 Vent Opened"]

        print("\nYou look around Classroom 2031:")
        if vent_inspected == "False":
            print("A loose, rattling air vent is on the right wall.")
        elif vent_opened == "False":
            print("The vent looks like it could be unscrewed with the right tool.")
        else:
            print("The vent cover is off, revealing a narrow passage you could crawl through.")
        print("- Possible exits: corridor")

    def handle_help():
        """Handles the player's 'help' command, displaying available commands."""
        vent_inspected = state["room_state"]["Classroom 2031 Vent Inspected"]
        vent_opened = state["room_state"]["Classroom 2031 Vent Opened"]

        handle_basic_help()
        print("- inspect vent        : Examine the air vent closely.")
        if vent_inspected == "True" and vent_opened == "False":
            if have_item("Small Screwdriver (Teachers Room 1)"):
                print("- open vent / use screwdriver  : Unscrew and open the vent (needs screwdriver).")
        if vent_opened == "True":
            print("- crawl through vent  : Crawl into the vent to Project Room 2.")

    def handle_inspect(item):
        """Handles the inspect command.

        Args:
            item: The object that needs inspecting (vent)
        """
        vent_opened = state["room_state"]["Classroom 2031 Vent Opened"]

        if item != "vent":
            print("❌ There is nothing interesting there.")
            return

        state["room_state"]["Classroom 2031 Vent Inspected"] = "True"

        if vent_opened == "True":
            print("The vent is open; a narrow tunnel leads forward.")
        else:
            print("The metal cover is held by a few screws. You'll need a screwdriver.")

    def handle_open(item):
        """ Handles the opening of the vent.

        Args:
            item: The object that needs opening (the vent)
        """
        vent_opened = state["room_state"]["Classroom 2031 Vent Opened"]

        if item != "vent":
            print("❌ You can't open that.")
            return
        if vent_opened == "True":
            print("The vent is already open.")
            return
        if not have_item("Small Screwdriver (Teachers Room 1)"):
            print("The screws won’t budge. You need a screwdriver.")
            return

        state["room_state"]["Classroom 2031 Vent Opened"] = "True"
        state["room_state"]["Classroom 2031 Vent Inspected"] = "True"
        print("You unscrew the cover. The tunnel beyond is just big enough to crawl through.")

    def handle_crawl():
        """Handle the 'crawl' command, allowing players to go to project room 2."""
        vent_opened = state["room_state"]["Classroom 2031 Vent Opened"]

        if vent_opened == "False":
            print("The vent is still closed. Unscrew it first.")
            return
        print("You crawl through the narrow passage and emerge in another room…")
        print("You’ve entered Project Room 2.")
        set_room_locked("Project Room 2", locked=False)
        set_room_completed("Classroom 2031")
        add_item("Vent Passage Key (Classroom 2031)")
        return "Project Room 2"

    def handle_go(destination):
        """Handle the players movement between areas.

        Args:
            destination: The destination the player wants to go ('corridor' or 'back')
        """
        if destination in ["corridor", "back"]:
            print("You step out of Classroom 2031 and return to the corridor.")
            return "Corridor"
        else:
            print(f"❌ You can't go to '{destination}' from here.")
            return None

    # Command loop
    while True:
        if (get_state().get('is_paused', False)):
            return get_state().get('current_room', 'Corridor')
        
        command = input("\n> ").strip().lower()

        if handle_basic_commands(command, handle_look, handle_help):
            continue
        if command in ("look around", "look room", "examine room"):
            handle_look()
        elif command in ("inspect vent", "check vent", "look vent", "examine vent"):
            handle_inspect("vent")
        elif command in ("open vent", "use screwdriver", "unscrew vent", "use screwdriver on vent"):
            handle_open("vent")
        elif command in ("crawl through vent", "enter vent", "go vent", "crawl vent"):
            result = handle_crawl()
            if result:
                return result
        elif command.startswith("go "):
            result = handle_go(command[3:].strip())
            if result:
                return result
        elif command in ("go corridor", "back", "leave", "exit"):
            return handle_go("corridor")
        else:
            print("❓ Unknown command. Type '?' to see available commands.")