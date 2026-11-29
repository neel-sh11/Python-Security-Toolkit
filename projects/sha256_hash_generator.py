import hashlib
import hmac


def calculate_hash(text):
    """Return the SHA-256 hash of text (encoded as UTF-8) as 64 hex characters."""
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def is_valid_sha256(value):
    """A SHA-256 hash is exactly 64 hexadecimal characters."""
    return len(value) == 64 and all(c in "0123456789abcdefABCDEF" for c in value)


def verify_hash(text, expected_hash):
    """Check whether text matches a known hash (constant-time comparison)."""
    return hmac.compare_digest(calculate_hash(text), expected_hash.strip().lower())


def bits_different(hash_a, hash_b):
    """Count how many of the 256 bits differ between two hashes."""
    return bin(int(hash_a, 16) ^ int(hash_b, 16)).count("1")


def hash_text():
    data = input("Enter text to generate hash: ")
    if data == "":
        print("Error: Input cannot be empty.")
        return
    print("\nCharacters hashed:", len(data))
    print("SHA-256 Hash:")
    print(calculate_hash(data))
    print("\nNote: spaces and line endings count. 'hello' and 'hello ' give different hashes.")


def verify_text():
    data = input("Enter the text: ")
    expected = input("Enter the expected SHA-256 hash: ").strip()
    if not is_valid_sha256(expected):
        print("Error: A SHA-256 hash must be 64 hexadecimal characters.")
    elif verify_hash(data, expected):
        print("\nMATCH: The text is unchanged (integrity verified).")
    else:
        print("\nMISMATCH: The text has been changed or the hash is wrong.")


def compare_texts():
    first = input("Enter the first text: ")
    second = input("Enter a slightly different text: ")
    hash_a, hash_b = calculate_hash(first), calculate_hash(second)
    print("\nHash 1:", hash_a)
    print("Hash 2:", hash_b)
    print(f"Bits that differ: {bits_different(hash_a, hash_b)} of 256")
    print("A tiny change in the input changes about half of the hash (the avalanche effect).")


def main():
    print("===== SHA-256 HASH GENERATOR =====")
    print("1. Generate a hash")
    print("2. Verify text against a hash")
    print("3. Compare two texts (avalanche effect)")
    choice = input("Choose an option: ").strip()

    if choice == "1":
        hash_text()
    elif choice == "2":
        verify_text()
    elif choice == "3":
        compare_texts()
    else:
        print("Invalid choice.")

    print("\nReminder: plain SHA-256 is for integrity checks. Do not use it to store passwords.")
    print("Use a slow, salted method such as bcrypt, scrypt or Argon2 for passwords.")


if __name__ == "__main__":
    main()
