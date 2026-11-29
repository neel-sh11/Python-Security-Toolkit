import getpass
import re
import string

# Small sample list of very common passwords (a real checker would use a large list).
COMMON_PASSWORDS = {
    "password", "passw0rd", "123456", "1234567", "12345678", "123456789", "1234567890",
    "111111", "000000", "qwerty", "abc123", "letmein", "welcome", "admin", "login",
    "iloveyou", "monkey", "dragon", "football", "master", "sunshine", "princess",
}
KEYBOARD_SEQUENCES = ("abcdefghijklmnopqrstuvwxyz", "0123456789", "qwertyuiop", "asdfghjkl", "zxcvbnm")
LEET_MAP = str.maketrans("@$!01345", "asioleas")


def is_common_password(password):
    """Detect common passwords, including 'Password1!' and 'P@ssw0rd' style variants."""
    lower = password.lower()
    base = lower.rstrip(string.digits + string.punctuation)
    candidates = {lower, base, lower.translate(LEET_MAP), base.translate(LEET_MAP)}
    return bool(candidates & COMMON_PASSWORDS)


def find_patterns(password):
    """Return a list of weak patterns found in the password."""
    lower = password.lower()
    found = []
    if re.search(r"(.)\1{2,}", password):
        found.append("repeated characters (like 'aaa')")
    for sequence in KEYBOARD_SEQUENCES:
        if any(lower[i:i + 4] in sequence or lower[i:i + 4] in sequence[::-1]
               for i in range(len(lower) - 3)):
            found.append("keyboard or alphabet sequence (like '1234' or 'qwer')")
            break
    return found


def check_password(password):
    length = len(password)
    score = sum([
        length >= 8,
        any(c.isupper() for c in password),
        any(c.islower() for c in password),
        any(c.isdigit() for c in password),
        any(c in string.punctuation for c in password),
    ])
    common = is_common_password(password)
    patterns = find_patterns(password)

    # Length and common-password checks matter more than character variety.
    if common or length < 8 or len(set(password)) <= 3:
        strength = "Weak"
    elif patterns:
        strength = "Moderate"
    elif length >= 16:
        strength = "Strong"
    elif score >= 4 and length >= 12:
        strength = "Strong"
    elif score >= 3:
        strength = "Moderate"
    else:
        strength = "Weak"

    print("\n===== PASSWORD SECURITY REPORT =====")
    print("Password Length:", length)
    print("Character Variety Score:", score, "/ 5")
    print("Password Strength:", strength)

    tips = []
    if common:
        tips.append("This is a very common password. Attackers try these first.")
    if length < 12:
        tips.append("Use at least 12 characters. Longer is stronger.")
    if score < 4 and length < 16:
        tips.append("Mix uppercase, lowercase, numbers and symbols, or use a long passphrase.")
    tips.extend(f"Avoid {p}." for p in patterns)
    print("\nSuggestions:" if tips else "\nSuggestion: Good password. Keep it unique for every account.")
    for tip in tips:
        print("-", tip)
    print("====================================")


def main():
    print("===== PASSWORD STRENGTH CHECKER =====")
    print("Do not enter real passwords you use today into tools you do not trust.")
    password = getpass.getpass("Enter a password to check (hidden): ")
    if password.strip() == "":
        print("Error: Password cannot be empty.")
    else:
        check_password(password)


if __name__ == "__main__":
    main()
