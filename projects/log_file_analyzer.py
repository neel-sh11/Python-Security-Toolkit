import argparse
import ipaddress
import sys
from collections import defaultdict
from pathlib import Path

DEFAULT_THRESHOLD = 3

# Used when no log file is given. Format: STATUS username ip_address
SAMPLE_LOGS = [
    "FAILED alice 192.168.1.10",
    "SUCCESS alice 192.168.1.10",
    "FAILED bob 192.168.1.20",
    "FAILED admin 192.168.1.50",
    "FAILED admin 192.168.1.50",
    "FAILED root 192.168.1.50",
    "FAILED admin 192.168.1.50",
    "SUCCESS admin 192.168.1.50",
    "SUCCESS john 192.168.1.20",
    "FAILED john 192.168.1.20",
    "THIS IS NOT A VALID LOG LINE",
]


def parse_line(line):
    """Return (status, username, ip) or None if the line is invalid."""
    parts = line.split()
    if len(parts) != 3:
        return None
    status, username, ip_address = parts
    status = status.upper()
    if status not in ("FAILED", "SUCCESS"):
        return None
    try:
        ipaddress.ip_address(ip_address)
    except ValueError:
        return None
    return status, username, ip_address


def analyze(lines, threshold):
    """Analyse log lines (assumed to be in time order) and return a result dictionary."""
    result = {"success": 0, "failed": 0, "invalid": 0}
    failures = defaultdict(int)
    users_tried = defaultdict(set)
    breached = set()  # IPs with a successful login after repeated failures

    for raw in lines:
        line = raw.strip()
        if not line:
            continue
        record = parse_line(line)
        if record is None:
            result["invalid"] += 1
            continue
        status, username, ip_address = record
        if status == "FAILED":
            result["failed"] += 1
            failures[ip_address] += 1
            users_tried[ip_address].add(username)
        else:
            result["success"] += 1
            if failures[ip_address] >= threshold:
                breached.add(ip_address)

    result.update(failures=failures, users_tried=users_tried, breached=breached)
    return result


def print_report(result, source, threshold):
    print("===== LOG FILE SECURITY ANALYZER =====")
    print("\nLog Source:", source)
    print("Successful Logins:", result["success"])
    print("Failed Logins:", result["failed"])
    print("Invalid Records:", result["invalid"])
    print(f"Alert threshold: {threshold} failed attempts from one IP")

    print("\n===== SUSPICIOUS IP ANALYSIS =====")
    suspicious = 0
    ranked = sorted(result["failures"].items(), key=lambda item: item[1], reverse=True)
    for ip_address, count in ranked:
        users = result["users_tried"][ip_address]
        print("IP Address:", ip_address)
        print("Failed Attempts:", count)
        print("Usernames Tried:", ", ".join(sorted(users)))
        flagged = False
        if count >= threshold:
            print("ALERT: Repeated failed logins (possible brute-force attempt).")
            flagged = True
        if len(users) >= threshold:
            print("ALERT: Many different usernames tried (possible password spraying).")
            flagged = True
        if ip_address in result["breached"]:
            print("CRITICAL: A successful login followed repeated failures. Investigate this account.")
            flagged = True
        if not flagged:
            print("Status: Normal")
        suspicious += flagged
        print("-----------------------------")

    print("\n===== FINAL SECURITY SUMMARY =====")
    print("Total Failed Logins:", result["failed"])
    print("Suspicious IP Addresses:", suspicious)
    print("IPs with success after repeated failures:", len(result["breached"]))
    print("Analysis Completed.")


def main():
    parser = argparse.ArgumentParser(description="Analyse login logs for suspicious activity.")
    parser.add_argument("logfile", nargs="?", type=Path,
                        help="log file with lines like 'FAILED alice 192.168.1.10' (default: built-in sample)")
    parser.add_argument("--threshold", type=int, default=DEFAULT_THRESHOLD,
                        help=f"failed attempts that trigger an alert (default: {DEFAULT_THRESHOLD})")
    args = parser.parse_args()

    if args.threshold < 1:
        parser.error("--threshold must be at least 1")

    if args.logfile is None:
        lines, source = SAMPLE_LOGS, "built-in sample data"
    else:
        try:
            lines = args.logfile.read_text(encoding="utf-8", errors="replace").splitlines()
        except OSError as error:
            print(f"Error reading '{args.logfile}': {error}", file=sys.stderr)
            sys.exit(1)
        source = str(args.logfile)

    print_report(analyze(lines, args.threshold), source, args.threshold)


if __name__ == "__main__":
    main()
