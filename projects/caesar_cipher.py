import string

UPPER = string.ascii_uppercase
LOWER = string.ascii_lowercase


def caesar_cipher(text, shift, mode):
    """Shift ASCII letters by `shift` positions. Other characters are unchanged."""
    if mode not in ("encrypt", "decrypt"):
        raise ValueError("mode must be 'encrypt' or 'decrypt'")
    if mode == "decrypt":
        shift = -shift

    result = []
    for char in text:
        if char in UPPER:
            result.append(UPPER[(UPPER.index(char) + shift) % 26])
        elif char in LOWER:
            result.append(LOWER[(LOWER.index(char) + shift) % 26])
        else:
            result.append(char)
    return "".join(result)


def brute_force(text):
    """Try all 25 shifts - shows why a Caesar cipher is easy to break."""
    for shift in range(1, 26):
        print(f"Shift {shift:2}: {caesar_cipher(text, shift, 'decrypt')}")


def main():
    print("===== CAESAR CIPHER TOOL =====")
    message = input("Enter your message: ")

    print("\n1. Encrypt")
    print("2. Decrypt")
    print("3. Brute-force decrypt (try all shifts)")
    choice = input("Choose an option: ").strip()

    if choice == "3":
        print()
        brute_force(message)
        return
    if choice not in ("1", "2"):
        print("Invalid choice.")
        return

    try:
        shift = int(input("Enter shift value (1-25): "))
    except ValueError:
        print("Error: Enter a valid number.")
        return
    if not 1 <= shift <= 25:
        print("Error: Shift must be between 1 and 25.")
        return

    mode = "encrypt" if choice == "1" else "decrypt"
    print(f"\n{mode.capitalize()}ed Message:", caesar_cipher(message, shift, mode))


if __name__ == "__main__":
    main()
