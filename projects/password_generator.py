import secrets
import string

MIN_LENGTH = 8
MAX_LENGTH = 128


def generate_password(length):
    """Generate a random password with at least one of each character type."""
    if not MIN_LENGTH <= length <= MAX_LENGTH:
        raise ValueError(f"Length must be between {MIN_LENGTH} and {MAX_LENGTH}.")

    characters = string.ascii_letters + string.digits + string.punctuation

    # Guarantee character variety
    password = [
        secrets.choice(string.ascii_uppercase),
        secrets.choice(string.ascii_lowercase),
        secrets.choice(string.digits),
        secrets.choice(string.punctuation),
    ]

    # Fill the remaining length
    password.extend(secrets.choice(characters) for _ in range(length - len(password)))

    # Shuffle securely so the guaranteed characters are not always first
    secrets.SystemRandom().shuffle(password)
    return "".join(password)


def main():
    print("===== SECURE PASSWORD GENERATOR =====")
    try:
        length = int(input(f"Enter password length ({MIN_LENGTH}-{MAX_LENGTH}): "))
        password = generate_password(length)
    except ValueError as error:
        message = str(error)
        print("Error:", message if message.startswith("Length") else "Please enter a valid number.")
        return

    print("\nGenerated Password:")
    print(password)
    print("\nPassword generated successfully.")
    print("Tip: store it in a password manager and use a different password for every account.")


if __name__ == "__main__":
    main()
