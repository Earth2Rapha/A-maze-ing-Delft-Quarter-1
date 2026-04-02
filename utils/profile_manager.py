"""
player_profile_manager.py

This module provides command-line utilities for managing player data and player profiles
in a game or application. It enables users to create new players and profiles, load existing
ones, and ensures unique names using input validation. All database operations are done
through utility functions provided in utils.database.

Main features:
    * Create, load, and list player accounts.
    * Create and manage multiple profiles per player.
    * Input validation to prevent duplicate names and invalid characters.
    * Modular validation code for improved maintainability.

Typical usage example:
    player_name = handle_player_name()
    if player_name:
        profile_name = handle_profile(player_name)
        # Proceed with game logic using the selected player/profile.

Related modules:
    utils.database -- Handles low-level storage and retrieval of player/profile data.
"""

import sys
from utils.database import (
    get_all_players,
    create_player,
    get_all_player_profiles,
    create_profile,
)

from utils.score_manager import (
    handle_scoreboard,
)


def prompt_until_valid(prompt: str, validator) -> str | None:
    """Prompt the user for input until valid or 'return' is entered.

    Args:
        prompt (str): The prompt string shown to the user.
        validator (Callable[[str], Tuple[bool, str]]): Function returning a tuple of
                (is_valid, error_message).

    Returns:
        str | None: The validated input from the user, or None if 'return' is entered.
    """
    while True:
        name = input(prompt).strip()
        if name.lower() == "return":
            return None
        valid, msg = validator(name)
        if valid:
            return name
        print(msg)


def get_new_player_name(players: list[str]) -> str | None:
    """Prompt for a new player name that does not already exist.

    Args:
        players (list[str]): The list of existing player names.

    Returns:
        str | None: The new player name if valid, or None to go back.
    """

    def validator(name: str):
        if not name:
            return False, "Name cannot be empty. Please try again."
        if name in players:
            return False, "Player name already exists. Please choose another name."
        if any(not c.isalnum() for c in name):
            return False, "Name must only contain letters and numbers."
        return True, ""

    return prompt_until_valid(
        "Enter a new player name (type 'return' to go back):\n> ", validator
    )


def get_player_name(players: list[str]) -> str | None:
    """Prompt for an existing player name.

    Args:
        players (list[str]): The list of existing player names.

    Returns:
        str | None: The player name if found, or None to go back.
    """

    def validator(name: str):
        if name not in players:
            return False, "Player name not found. Please try again."
        return True, ""

    return prompt_until_valid(
        "\nEnter the player name (type 'return' to go back):\n> ", validator
    )


def handle_player_name() -> str | None:
    """Show player management menu to create or load player data.

    Returns:
        str | None: The selected player name, or None if the user exits.
    """
    players = get_all_players()
    while True:
        print("\nPlayer Management Menu:")
        print("1. Load existing player data")
        print("2. Create new player data")
        print("3. Show scoreboard")
        print("4. Exit the game")
        action = input("> ").strip()
        match action:
            case "1":
                name = get_player_name(players)
                if name:
                    return name
            case "2":
                name = get_new_player_name(players)
                if name:
                    create_player(name)
                    return name
            case "3":
                handle_scoreboard()
            case "4":
                print("Exiting the game.")
                sys.exit()
            case _:
                print("Invalid option. Please enter a number between 1 and 3.")


def get_new_profile_name(names: list[str]) -> str | None:
    """Prompt for a new profile name that does not already exist.

    Args:
        names (list[str]): The list of existing profile names.

    Returns:
        str | None: The new profile name if valid, or None to go back.
    """

    def validator(name: str):
        if not name:
            return False, "Name cannot be empty. Please try again."
        if name in names:
            return False, "Profile name already exists. Please choose another name."
        if any(not c.isalnum() for c in name):
            return False, "Name must only contain letters and numbers."
        return True, ""

    return prompt_until_valid(
        "\nEnter a new profile name (type 'return' to go back):\n> ", validator
    )


def get_profile_name(names: list[str]) -> str | None:
    """Prompt for an existing profile name.

    Args:
        names (list[str]): The list of existing profile names.

    Returns:
        str | None: The profile name if found, or None to go back.
    """

    def validator(name: str):
        if name not in names:
            return False, "Profile name not found. Please try again."
        return True, ""

    return prompt_until_valid(
        "\nEnter the profile name (type 'return' to go back):\n> ", validator
    )


def handle_profile(player_name: str) -> str | None:
    """Show profile management menu for the specified player.

    Args:
        player_name (str): The selected player name.

    Returns:
        str | None: The chosen profile name, None to go back, or exit if chosen.
    """
    profiles = get_all_player_profiles(player_name)
    while True:
        print(f"\nAvailable profiles for {player_name}:")
        for profile in profiles:
            print(f"- {profile}")
        print()
        print("1. Load existing profile")
        print("2. Create new profile")
        print("3. Return to previous menu")
        print("4. Show scoreboard")
        print("5. Exit the game")
        action = input("> ").strip()
        match action:
            case "1":
                profile = get_profile_name(profiles)
                if profile:
                    return profile
            case "2":
                profile = get_new_profile_name(profiles)
                if profile:
                    create_profile(profile, player_name)
                    return profile
            case "3":
                return None
            case "4":
                handle_scoreboard()
            case "5":
                print("Exiting the game.")
                sys.exit()
            case _:
                print("Invalid option. Please enter a number between 1 and 4.")
