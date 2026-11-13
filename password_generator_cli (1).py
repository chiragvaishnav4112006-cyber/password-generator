"""Task 3 - Random Password Generator (Beginner tier, command line).

Uses the `random` and `string` modules as per the beginner tech stack.
Note: `random` is NOT cryptographically secure. See the advanced (GUI)
version, which uses `secrets`, for real-world use.
"""

import random
import string

MIN_LENGTH = 8
MAX_LENGTH = 128

CHAR_SETS = {
    "uppercase letters": string.ascii_uppercase,
    "lowercase letters": string.ascii_lowercase,
    "numbers": string.digits,
    "symbols": string.punctuation,
}


def ask_length():
    """Keep asking until the user enters a valid length."""
    while True:
        raw = input(f"Password length (min {MIN_LENGTH}, max {MAX_LENGTH}): ").strip()
        if not raw.isdigit():
            print("  Invalid input: please enter a whole number.")
            continue
        length = int(raw)
        if length < MIN_LENGTH:
            print(f"  Too short: minimum length is {MIN_LENGTH}.")
        elif length > MAX_LENGTH:
            print(f"  Too long: maximum length is {MAX_LENGTH}.")
        else:
            return length


def ask_yes_no(question):
    """Ask a y/n question and return True/False."""
    while True:
        answer = input(f"{question} (y/n): ").strip().lower()
        if answer in ("y", "yes"):
            return True
        if answer in ("n", "no"):
            return False
        print("  Please answer 'y' or 'n'.")


def ask_character_types():
    """Ask which character types to include; at least 2 must be chosen."""
    while True:
        chosen = [name for name in CHAR_SETS if ask_yes_no(f"Include {name}?")]
        if len(chosen) >= 2:
            return chosen
        print("  Please select at least 2 character types.\n")


def generate_password(length, chosen_types):
    """Build a password that contains at least one char of each chosen type."""
    # Guarantee one character from every selected type...
    password_chars = [random.choice(CHAR_SETS[name]) for name in chosen_types]

    # ...then fill the rest from the combined pool.
    pool = "".join(CHAR_SETS[name] for name in chosen_types)
    password_chars += [random.choice(pool) for _ in range(length - len(password_chars))]

    random.shuffle(password_chars)
    return "".join(password_chars)


def main():
    print("=== Random Password Generator ===\n")
    while True:
        length = ask_length()
        chosen_types = ask_character_types()
        password = generate_password(length, chosen_types)
        print(f"\nYour password: {password}\n")

        if not ask_yes_no("Generate another password?"):
            print("Goodbye! Stay safe online.")
            break
        print()


if __name__ == "__main__":
    main()
