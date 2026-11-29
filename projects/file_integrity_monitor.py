import argparse
import hashlib
import json
import tempfile
from pathlib import Path

CHUNK_SIZE = 4096


def calculate_file_hash(path):
    """Return the SHA-256 hash of a file, reading it in chunks."""
    sha256 = hashlib.sha256()
    with open(path, "rb") as file:
        while True:
            data = file.read(CHUNK_SIZE)
            if not data:
                break
            sha256.update(data)
    return sha256.hexdigest()


def build_snapshot(folder):
    """Return {relative_path: sha256} for every readable file under `folder`."""
    folder = Path(folder)
    snapshot = {}
    for path in sorted(folder.rglob("*")):
        if path.is_file():
            try:
                snapshot[path.relative_to(folder).as_posix()] = calculate_file_hash(path)
            except OSError as error:
                print(f"Warning: could not read {path}: {error}")
    return snapshot


def compare(baseline, current):
    """Return (modified, deleted, added) file lists."""
    modified = [p for p in baseline if p in current and baseline[p] != current[p]]
    deleted = [p for p in baseline if p not in current]
    added = [p for p in current if p not in baseline]
    return modified, deleted, added


def print_report(modified, deleted, added):
    print("\n===== SECURITY REPORT =====")
    if not (modified or deleted or added):
        print("Status: File integrity maintained. No changes found.")
        return
    print("ALERT: Changes detected!")
    for label, files in (("Modified", modified), ("Deleted", deleted), ("Added", added)):
        for name in files:
            print(f"  {label}: {name}")


def save_baseline(snapshot, baseline_file):
    with open(baseline_file, "w", encoding="utf-8") as file:
        json.dump(snapshot, file, indent=2)


def load_baseline(baseline_file):
    with open(baseline_file, encoding="utf-8") as file:
        return json.load(file)


def run_demo():
    """Self-contained demo in a temporary folder (no real files are touched)."""
    with tempfile.TemporaryDirectory() as folder:
        folder = Path(folder)
        (folder / "important_file.txt").write_text("Original confidential information.", encoding="utf-8")
        (folder / "notes.txt").write_text("Meeting notes.", encoding="utf-8")
        (folder / "old_report.txt").write_text("Old report.", encoding="utf-8")

        baseline = build_snapshot(folder)
        print("Baseline created for", len(baseline), "files.")

        # Simulate an attack
        with open(folder / "important_file.txt", "a", encoding="utf-8") as file:
            file.write(" Modified content.")
        (folder / "old_report.txt").unlink()
        (folder / "backdoor.txt").write_text("unexpected file", encoding="utf-8")

        print_report(*compare(baseline, build_snapshot(folder)))


def main():
    parser = argparse.Arg
