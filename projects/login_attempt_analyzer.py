# Login Attempt Analyzer (beginner version, predefined records)

THRESHOLD = 3  # failed attempts from one IP that trigger an alert

logs = [
    "FAILED alice 192.168.1.10",
    "FAILED bob 192.168.1.20",
    "SUCCESS alice 192.168.1.10",
    "FAILED admin 192.168.1.50",
    "FAILED admin 192.168.1.50",
    "FAILED admin 192.168.1.50",
    "FAILED john 192.168.1.20",
    "BROKEN LINE",
]

failed_attempts = {}
invalid_records = 0

for log in logs:
    details = log.split()

    # Skip malformed records instead of crashing
    if len(details) != 3:
        invalid_records += 1
        continue

    status, username, ip_address = details

    if status.upper() == "FAILED":
        failed_attempts[ip_address] = failed_attempts.get(ip_address, 0) + 1

print("===== LOGIN SECURITY REPORT =====")
print("Invalid records skipped:", invalid_records)

if not failed_attempts:
    print("No failed login attempts found.")

for ip, count in sorted(failed_attempts.items(), key=lambda item: item[1], reverse=True):
    print("IP Address:", ip)
    print("Failed Attempts:", count)

    if count >= THRESHOLD:
        print("ALERT: Suspicious login activity!")
    else:
        print("Status: Normal")

    print("-----------------------------")

print("Analysis completed.")
