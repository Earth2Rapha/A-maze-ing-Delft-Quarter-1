# Todo list

## Version Control

- Put database file creation in SQLite or use some other method to get rid of conflicts. (such as .gitignore)

## Corridor, Database, Rooms

- Make another room data (status) or something called ``available``
- Should be used to hint the player to enter that room, but that available room remains locked
- Make an emoji in corridor, indicating that.
- Maybe open door emoji

## Front Desk Office

- Documentation
- Let the user go back to corridor for whatever reason
- I don't think just exiting the game if user failed to wore an parachute is a good idea, since the game is not saved, imagine someone have to redo everything from beginning. And not to mention currently if you want to save the game, you use pause, but pause actually exits the game.

## Completion Room

- Missing Documentation

## Project Room 1

- Change the API call to look around or somewhere else, so the user doesn't risk 1 wrong attempt to know that the weather service is down.
- Fix the code given. Make it with the format of ``_ _ 9 _  _ (Project Room 1)`` or something like that.
- If your API returns an unknown value, make player solve the math question.
- Set room completed

## Project Room 2

- Repeated go command in help.
- Integrate with Adrian's command handler.

## Classroom 2.031

- Local variables such as ``vent_opened, vent_inspected`` should use room_state, so it is saved.

## Teachers room 1

- Documentation
- Use room_state for state of the room, so it is saved.
- Integrate with Adrian's command handler.

## Score

- Adding functions & method to score calculation

## Messages

- In Corridor, maybe we could give a better message that includes meaning of each emojis
- Better intro & outro right?

## Test & Debugging

- Try to test and debug code from Thursday or today.

## Potential Changes

- Making rooms into classes, easier optimization with commands and better consistency.

```py
import sys

class BaseRoom:
    def __init__(
        self, name: str, available: bool, locked: bool, visited: bool, completed: bool
    ):
        self.name = name
        self.available = available
        self.locked = locked
        self.visited = visited
        self.completed = completed

    def enter(self):
        raise NotImplementedError

    def handle_basic_commands(self, command):
        if command in ("help", "?"):
            self.handle_help()
            return True

        elif command == "look around":
            self.handle_look()
            return True

        elif command == "pause":
            self.handle_pause()
            return True

        elif command in ("inventory", "inv"):
            self.handle_inventory()
            return True

        elif command == "quit":
            print(
                "👋 You drop your backpack, leave the maze behind, and step back into the real world."
            )
            sys.exit()

        return False

    def handle_help(self):
        print(
            "\nAvailable commands:\n"
            "- look around         : Examine the room and its contents.\n"
            "- go corridor / back  : Leave the room and return to the corridor.\n"
            "- ? / help            : Show this help message.\n"
            "- inventory / inv     : Check your inventory.\n"
            "- pause               : Pause the game\n"
            "- quit                : Quit the game entirely."
        )

    def handle_look(self):
        print(f"\nYou look around the {self.name}. There's not much to see here yet.")

    def handle_pause(self):
        print("\n⏸ Game paused. Your progress has been saved.\n")
        save_inventory(state["profile_id"], state["inventory"])
        save_room_data(state["profile_id"], state["rooms_data"])
        save_room_state(state["profile_id"], state["room_state"])

        update_profile(state)
        sys.exit()

    def handle_inventory(self):
        """Display the player's current inventory."""

        if state["inventory"]:
            print("\n🎒 Your inventory contains:")
            for item in state["inventory"]:
                print(f"- {item}")
        else:
            print("\n🎒 Your inventory is empty.")
```

Then make each room as a subclass

```py
class Lab2003(BaseRoom):
    def enter(self):
        set_room_visited("Lab 2003")

    print(
        "\n🏫 You enter Lab 2003, a room filled with electronic components and tools."
        "\nA student is working on a pick & place machine but seems to be struggling."
    )

    while True:
        command = input("\n> ").strip().lower()

        if handle_basic_commands(command, handle_look, handle_help):
            continue

        elif command.startswith("give "):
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
                    "They need a 220 Ohm resistor."
                )

        elif command.startswith("go "):
            destination = command.split(" ", 1)[1]
            if dest := handle_go(destination):
                return dest

        elif command == "hint":
            print("💡 Hint: The last digit of a SMD resistor code is the multiplier.")

        else:
            print("❌ Invalid command. Type 'help' or '?' for a list of commands.")

    def handle_look(self):
        print(
            "\nYou see a student trying to work on a pick & place machine."
            "\nYou walk over to the student and see there are many SMD components scattered around."
            "\nThe student looks frustrated. Asking you for help."
            "\nCan you help me find the resistor I need?"
            "\n\n You check the table, and see 5 different resistors, labeled with:"
            "\n222, 221, 103, 223, 220."
            "\nThe student need a 220 Ohm resistor."
        )

    def handle_help(self):
        super().handle_help()
        print("- give <item>   : Give an item to the student.")
        print("- hint          : Get a hint for the resistor puzzle.")
```
