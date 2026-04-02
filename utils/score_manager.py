"""Score management module for the A-maze-ing Delft game.

This module handles score calculations, status displays, and scoreboard generation.
It provides functions to track player progress, calculate scores based on time and
completion, and persist scores to the database.
"""

from time import time
from utils.database import (
    get_all_players,
    get_all_player_profiles,
    get_profile_details_by_id,
    get_all_room_statuses,
    get_profile_details_by_names,
    save_player_score,
    get_penalty_from_database,
)

# Constants
TOTAL_ROOMS = 13
SCORE_TIME_BASELINE = 60  # 1 minute baseline for time scoring
ROOM_COMPLETION_POINTS = 100
TIME_BONUS_MAX = 700
TIME_BONUS_MIN = 250  # floor bonus after long times
BASELINE_TIME = 60  # 1 minute (in seconds)
DECAY_RATE = 0.3  # controls how fast it decreases


def _get_current_game_state(state: dict, profile_data: tuple) -> dict:
    """Calculate current game state metrics including penalties.

    Args:
        state: Current game state dictionary with start_time and rooms_data.
        profile_data: Profile data tuple (name, play_time, player_id, score, player_name).

    Returns:
        Dictionary containing current_time, current_rooms_completed, current_score,
        current_penalty, and final_score (score minus penalty).
    """
    current_time = int(profile_data[1]) + int(time() - state["start_time"])
    current_rooms_completed = get_rooms_completed(state["rooms_data"])
    base_score = calculate_score(current_time, current_rooms_completed)
    current_penalty = state["penalty"]
    final_score = max(0, base_score - current_penalty)  # Don't go below 0

    return {
        "current_time": current_time,
        "current_rooms_completed": current_rooms_completed,
        "current_score": base_score,
        "current_penalty": current_penalty,
        "final_score": final_score,
    }


def _format_time(seconds: int) -> str:
    """Format seconds into a human-readable time string.

    Args:
        seconds: Time in seconds.

    Returns:
        Formatted time string (e.g., "5m 30s" or "90s").
    """
    if seconds >= 60:
        minutes = seconds // 60
        remaining_seconds = seconds % 60
        return f"{minutes}m {remaining_seconds}s"
    return f"{seconds}s"


def handle_status(state: dict) -> None:
    """Display the current status of the player's session.

    Retrieves and displays the player name, profile name, elapsed play time,
    calculated score, and the number of rooms completed for the currently active profile.

    Args:
        state: A dictionary representing the current game state.
               Must contain "profile_id", "start_time", and "rooms_data".
    """
    print("******************* STATUS **************************")
    profile_data = get_profile_details_by_id(state["profile_id"])
    if not profile_data:
        print("No profile data found for profile_id:", state["profile_id"])
        return

    # Get saved data from database
    room_data = get_all_room_statuses(state["profile_id"])
    saved_rooms_completed = get_rooms_completed(room_data)
    saved_score = (
        profile_data[3]
        if profile_data[3] is not None and profile_data[3] > 0
        else calculate_score(profile_data[1], saved_rooms_completed)
    )

    penalty = int(profile_data[4])
    final_score = saved_score - penalty

    # Get current game state
    current_state = _get_current_game_state(state, profile_data)

    saved_rooms_str = f"{saved_rooms_completed}/{TOTAL_ROOMS}"
    current_rooms_str = f"{current_state['current_rooms_completed']}/{TOTAL_ROOMS}"

    # Print comparison table
    print("\n+========================= STATUS COMPARISON ==========================+")
    print(f"| {'Parameter':<20} | {'Saved Status':<20} | {'Current Status':<20} |")
    print("+======================+======================+======================+")
    print(f"| {'Player name':<20} | {profile_data[5]:<20} | {profile_data[5]:<20} |")
    print(f"| {'Profile name':<20} | {profile_data[0]:<20} | {profile_data[0]:<20} |")
    print(
        f"| {'Time elapsed':<20} | {_format_time(profile_data[1]):<20} | {_format_time(current_state['current_time']):<20} |"
    )
    print(
        f"| {'Base Score':<20} | {saved_score:<20.2f} | {current_state['current_score']:<20.2f} |"
    )
    print(
        f"| {'Penalty':<20} | {penalty:<20} | {current_state['current_penalty']:<20} |"
    )
    print(
        f"| {'Final Score':<20} | {final_score:<20.2f} | {current_state['final_score']:<20.2f} |"
    )
    print(
        f"| {'Rooms visited':<20} | {saved_rooms_str:<20} | {current_rooms_str:<20} |"
    )
    print("+======================+======================+======================+\n")


def handle_scoreboard(top_n: int = 5) -> None:
    """Generate and display the top players on the scoreboard.

    Loads all players and their associated profiles from the database, calculates
    their scores based on progress and play time, and prints a formatted
    scoreboard sorted in descending order by score.

    Args:
        top_n: Number of top players to display (default: 5).
    """
    print("******************* SCOREBOARD **************************")

    players = get_all_players()
    if not players:
        print("\nNo players found in the database.\n")
        return

    scoreboard = []

    # Gather all players' scores
    for player in players:
        profiles = get_all_player_profiles(player)
        for profile in profiles:
            data = get_profile_details_by_names(player, profile)
            if not data:
                continue

            # Get profile_id to fetch penalty
            profile_id = data[3]
            room_data = get_all_room_statuses(profile_id)
            rooms_completed = get_rooms_completed(room_data)

            # Use saved score if available, otherwise calculate
            base_score = (
                data[2]
                if data[2] is not None and data[2] > 0
                else calculate_score(data[1], rooms_completed)
            )

            # Get penalty and calculate final score
            penalty = get_penalty_from_database(profile_id)
            final_score = base_score - penalty

            scoreboard.append(
                {
                    "player": player,
                    "profile": profile,
                    "rooms_completed": rooms_completed,
                    "time_played": data[1],
                    "base_score": base_score,
                    "penalty": penalty,
                    "score": final_score,
                }
            )

    if not scoreboard:
        print("\nNo scores to display.\n")
        return

    # Sort players by score (highest first), then by time (fastest first) as tiebreaker
    scoreboard.sort(key=lambda x: (-x["score"], x["time_played"]))

    # Show only top N
    top_players = scoreboard[:top_n]

    print(f"\n{'=' * 60}")
    print(f"{'TOP ' + str(len(top_players)) + ' PLAYERS':^60}")
    print(f"{'=' * 60}\n")

    # Print formatted scoreboard
    for rank, entry in enumerate(top_players, start=1):
        medal = (
            "🥇"
            if rank == 1
            else "🥈" if rank == 2 else "🥉" if rank == 3 else f"{rank}."
        )
        print(f"{medal} {entry['player']} ({entry['profile']})")
        print(f"   Final Score: {entry['score']:.2f} points")
        if entry["penalty"] > 0:
            print(
                f"   Base Score: {entry['base_score']:.2f} - Penalty: {entry['penalty']}"
            )
        print(f"   Rooms completed: {entry['rooms_completed']}/{TOTAL_ROOMS}")
        print(f"   Time played: {_format_time(entry['time_played'])}")
        print("-" * 60)


def get_rooms_completed(rooms_data: dict) -> int:
    """Count how many rooms have been fully completed by the player.

    A room is considered completed if its last value in the list equals 1.

    Args:
        rooms_data (dict): A dictionary mapping room names to
                        lists of integers representing room states.

    Returns:
        int: The total number of rooms completed.
    """
    rooms_completed = sum(
        1 for _, values in rooms_data.items() if values and bool(values[-1])
    )
    return rooms_completed


def calculate_score(elapsed_time: float, rooms_completed: int) -> float:
    """Compute a gameplay score based on elapsed time and progress.

    The score formula rewards progress (rooms completed) and adjusts for
    elapsed time. Faster completion yields a higher score.

    Formula:
        score = (rooms_completed * ROOM_COMPLETION_POINTS) + time_bonus
        where time_bonus = TIME_BONUS_MAX / (1 + elapsed_time / SCORE_TIME_BASELINE)

    Args:
        elapsed_time: The elapsed play time in seconds.
        rooms_completed: The number of rooms completed by the player.

    Returns:
        The final calculated score, rounded to two decimal places.

    Example:
        >>> calculate_score(30, 5)  # 30 seconds, 5 rooms
        566.67
        >>> calculate_score(120, 13)  # 2 minutes, all rooms
        1333.33
    """

    # Ensure elapsed_time is positive
    elapsed_time = max(elapsed_time, 0.001)

    # Exponential decay: starts near max, approaches min
    time_bonus = TIME_BONUS_MIN + (TIME_BONUS_MAX - TIME_BONUS_MIN) * (
        1 / (1 + (elapsed_time / BASELINE_TIME) ** DECAY_RATE)
    )

    score = (rooms_completed * ROOM_COMPLETION_POINTS) + time_bonus
    return round(score, 2)


def save_score(state: dict) -> bool:
    """Save the current calculated score to the database.

    Calculates the current score based on the current game state
    (elapsed time and rooms completed) and saves it to the database.

    Args:
        state: The current game state containing profile_id,
               start_time, and rooms_data.

    Returns:
        True if score was saved successfully, False otherwise.
    """
    profile_data = get_profile_details_by_id(state["profile_id"])
    if not profile_data:
        print("Warning: Could not save score - profile not found.")
        return False

    # Calculate current game state
    current_state = _get_current_game_state(state, profile_data)

    # Save the calculated score to the database
    save_player_score(current_state["current_score"], state["profile_id"])

    return True


def add_penalty(penalty_points: int, state: dict) -> None:
    """Add penalty points to the player's profile in the current game state.

    Args:
        penalty_points: The number of penalty points to add.
        state: The current state.
    """

    state["penalty"] = state.get("penalty", 0) + penalty_points
    print(
        "⚠️  Penalty added:",
        penalty_points,
        "points. Total penalty:",
        state["penalty"],
        "points.",
    )


def get_penalty(state: dict, profile_id: int | None = None) -> int:
    """Retrieve the current penalty points from the game state or database.

    This function is flexible to support being called with either just the
    in-memory `state` (the common case in the game loop and unit tests) or
    with a `profile_id` to fetch the penalty for another profile from the DB.

    Args:
        state: The current state dictionary (must be provided).
        profile_id: Optional profile id. If omitted or matches the current
                    state profile, the function returns the value from
                    `state['penalty']`. Otherwise it fetches the penalty
                    from the database for the provided profile.

    Returns:
        The current penalty points (int).
    """

    # If no profile_id specified or it matches current profile, return from state
    if profile_id is None or profile_id == state.get("profile_id"):
        return int(state.get("penalty", 0))

    # Otherwise, fetch from database for other profiles
    return get_penalty_from_database(profile_id)
