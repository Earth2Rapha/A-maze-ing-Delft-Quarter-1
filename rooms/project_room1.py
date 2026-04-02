"""Project Room 1

This room presents a challenge where the player encounters a guard. The guard
asks either a live weather question (fetched from Open-Meteo API) or, if the API
fails, a simple math problem. The player must answer correctly to receive a
paper and mark the room as completed.

Items available:
- Paper '_ _ 9 _ _' (from the guard)

Player objectives:
- Answer the guard's question correctly (weather or math)
- Receive the paper award
- Exit to corridor
"""

import requests
from utils.utils import (
    handle_basic_help,
    handle_basic_commands,
    add_item,
    have_item,
    get_state,
)
from utils.room_state_manager import (
    set_room_visited,
    set_room_completed,
)
from utils.score_manager import (
    add_penalty,
)


def handle_help():
    """Display help commands available in Project Room 1."""
    state = get_state()
    guard_state = state["room_state"].setdefault("Project Room 1 Guard", "False")
    challenge_displayed = state["room_state"].setdefault(
        "Project Room 1 Challenge Displayed", "False"
    )

    handle_basic_help()

    if guard_state == "False" and challenge_displayed == "True":
        print("- answer <text>       : Answer the guard’s question.")


def give_paper():
    """Reward the player with a paper after passing the challenge."""
    state = get_state()
    print("The guard smiles and hands you a folded note.")
    print("Inside, it reads: '_ _ 9 _ _'")
    state["room_state"]["Project Room 1 Guard"] = "True"
    set_room_visited("Project Room 1")

    if not have_item("_ _ 9 _ _ (Project Room 1)"):
        add_item("_ _ 9 _ _ (Project Room 1)")
        set_room_completed("Project Room 1")

    print("✅ Challenge complete! You should now proceed to the corridor.")


def get_weather_condition():
    """Fetch the current weather condition from the Open-Meteo API."""
    try:
        url = "https://api.open-meteo.com/v1/forecast?latitude=52.01140173&longitude=4.35839&current_weather=true"
        data = requests.get(url, timeout=5).json()
        code = data["current_weather"]["weathercode"]

        weather_map = {
            0: "sunny",
            1: "sunny",
            2: "cloudy",
            3: "cloudy",
            45: "foggy",
            48: "foggy",
            51: "rainy",
            53: "rainy",
            55: "rainy",
            61: "rainy",
            63: "rainy",
            65: "rainy",
            71: "snowy",
            73: "snowy",
            75: "snowy",
            80: "rainy",
            81: "rainy",
            82: "rainy",
            95: "stormy",
            96: "stormy",
            99: "stormy",
        }

        return weather_map.get(code, None)
    except requests.RequestException:
        return None


def begin_challenge():
    """Initialize the guard's challenge but do not display it yet."""
    correct_weather_answer = get_weather_condition()
    math_question_active = False
    return math_question_active, correct_weather_answer


def handle_look(math_question_active, challenge_displayed):
    """Describe the room when the player looks around and display guards message.

    Args:
        math_question_active (bool): True if the math challenge is active
        challenge_displayed (bool): True if the guard's challenge has already been displayed

    Returns:
        bool: Updated challenge_displayed flag
    """
    state = get_state()
    guard_state = state["room_state"].setdefault("Project Room 1 Guard", "False")

    if guard_state == "False":
        if not challenge_displayed:
            print("\nYou look around the room.")
            print("A guard blocks your view and approaches with a question.")
            if math_question_active:
                print("⚠ The guard squints at his phone. 'Weather service down…'")
                print("'Answer this instead: What is 123 + 34?'")
            else:
                print("'Tell me… what is the weather like right now?'")
                print("(Possible answers: sunny, cloudy, foggy, rainy, snowy, stormy)")
            challenge_displayed = True
            state["room_state"]["Project Room 1 Challenge Displayed"] = "True"
        else:
            print("\nThe guard waits for your answer.")
    else:
        print("\nYou look around the room...")
        print("- The guard is relaxed now.")
        print("- You already have the paper: '_ _ 9 _ _ (Project Room 1)'")
        print("- Exit available: corridor")

    return challenge_displayed


def handle_answer(
    answer, math_question_active, correct_weather_answer, challenge_displayed
):
    """Checks player response to guard and gives feedback. Awards paper if correct.

    Args:
        answer (str): Player's input
        math_question_active (bool): True if math challenge is active
        correct_weather_answer (str | None): Correct weather answer if available
        challenge_displayed (bool): True if the guard's challenge has already been displayed

    Returns:
        tuple[bool, str | None, bool]:
            math_question_active: Updated math challenge flag
            correct_weather_answer: Updated correct weather answer
            challenge_displayed: Updated challenge_displayed flag
    """
    state = get_state()
    guard_state = state["room_state"].setdefault("Project Room 1 Guard", "False")

    if guard_state == "True":
        print("✅ You already solved the challenge. Proceed to another room.")
        return math_question_active, correct_weather_answer, challenge_displayed

    if not challenge_displayed:
        print("❌ The guard hasn't asked a question yet. Look around first.")
        return math_question_active, correct_weather_answer, challenge_displayed

    # Math challenge
    if math_question_active:
        if answer == "157":
            print("✅ Correct! You pass the math challenge.")
            math_question_active = False
            give_paper()
        else:
            print("❌ Incorrect. Try again: 123 + 34 = ?")
            add_penalty(250, get_state())
        return math_question_active, correct_weather_answer, challenge_displayed

    # Weather challenge
    if correct_weather_answer is None:
        math_question_active = True
        print("⚠ Weather unavailable — solve this instead: 123 + 34 = ?")
        return math_question_active, correct_weather_answer, challenge_displayed

    if answer == correct_weather_answer:
        print(f"✅ Correct! It is {correct_weather_answer}.")
        give_paper()
    else:
        print("❌ Wrong. Try again.")
        add_penalty(75, get_state())

    return math_question_active, correct_weather_answer, challenge_displayed


def handle_go(destination):
    """Move the player out of Project Room 1 to another room, if valid.

    Args:
        destination (str): The intended destination (e.g., "corridor" or "back")
    """
    if destination in ["corridor", "back"]:
        print("🚪 You leave the room and step into the corridor.")
        return "Corridor"
    print(f"❌ You can’t go to '{destination}' from here.")
    return None


def enter_project_room1():
    """Enter Project Room 1 and handle interactions like Classroom 2015 style."""
    print("\n🚪 You enter Project Room 1.")
    print("The room feels quiet, but a guard is stationed inside, watching closely.")
    set_room_visited("Project Room 1")

    if have_item("_ _ 9 _ _ (Project Room 1)"):
        print("Ah, it's you again,' the guard says. 'I already gave you the paper.'")
        return "Corridor"

    math_question_active, correct_weather_answer = begin_challenge()
    challenge_displayed = False

    # --- Command loop ---
    while True:
        if (get_state().get('is_paused', False)):
            return get_state().get('current_room', 'Corridor')
        
        command = input("\n> ").strip().lower()

        # Treat look/look around first
        if command == "look around":
            challenge_displayed = handle_look(math_question_active, challenge_displayed)
            continue

        # Basic commands like help, inventory, etc.
        if handle_basic_commands(command, None, handle_help):
            continue

        # Answer challenge
        elif command.startswith("answer "):
            answer_text = command[7:].strip()
            math_question_active, correct_weather_answer, challenge_displayed = (
                handle_answer(
                    answer_text,
                    math_question_active,
                    correct_weather_answer,
                    challenge_displayed,
                )
            )
            continue

        # Move between rooms
        elif command.startswith("go "):
            destination = command[3:].strip()
            result = handle_go(destination)
            if result:
                return result

        else:
            print("❓ Unknown command. Type '?' to see available commands.")
