# Python Security Toolkit

A collection of 12 beginner-friendly Python projects covering cybersecurity fundamentals: password security, hashing, file integrity, network scanning, log analysis and security reporting.

> Built for learning. Some tools use simulated data and simplified checks, so they are **not** substitutes for professional security tools.

---

## Projects at a Glance

| # | Tool | Category | What it does | Key modules |
|---|---|---|---|---|
| 01 | Password Strength Checker | Passwords | Scores a password out of 5 on length, case, digits and symbols, then rates it weak, moderate or strong with tips | built-ins |
| 02 | Secure Password Generator | Passwords | Generates random passwords with guaranteed character variety and length validation | `secrets` |
| 03 | SHA-256 Text Hash Generator | Cryptography | Hashes user text (UTF-8) with SHA-256 and handles empty input | `hashlib` |
| 04 | Login Attempt Analyzer | Monitoring | Counts failed logins per IP in predefined records and flags IPs with 3 or more failures | built-ins |
| 05 | TCP Port Scanner | Network | Tests selected TCP ports on a target IP, shows service names and a summary | `socket` |
| 06 | File Integrity Monitor | Monitoring | Hashes files in chunks and compares original and updated hashes to detect changes | `hashlib` |
| 07 | Log File Analyzer | Monitoring | Reads a log file, counts successes and failures, finds invalid entries and flags suspicious IPs | built-ins |
| 08 | IP Address Validator | Network | Validates IPv4 and IPv6 and classifies them as private, public or special-purpose | `ipaddress` |
| 09 | Suspicious URL Checker | Network | Scores a URL on keywords, IP hostnames, length and HTTPS, then rates LOW, MEDIUM or HIGH | `urllib.parse` |
| 10 | File Metadata Inspector | Forensics basics | Shows name, extension, size, timestamps, MIME type and SHA-256 of a file | `os`, `mimetypes` |
| 11 | Caesar Cipher Tool | Cryptography | Encrypts and decrypts letters with a shift, keeping other characters unchanged | built-ins |
| 12 | Security Audit Report Generator | Reporting | Checks predefined controls, scores them, suggests fixes and exports a text report | `datetime` |

---

## Skills Demonstrated

- Password security and secure random generation
- Cryptographic hashing and file integrity checking
- Network basics: TCP connections, IP classification
- Log analysis and detection of repeated failed logins
- Input validation and exception handling
- Simple risk scoring and report generation

---

## Getting Started

The tools use Python's standard library, so no extra packages are needed.

```bash
git clone https://github.com/neel-sh11/Python-Security-Toolkit.git
cd Python-Security-Toolkit
python3 <script_name>.py
```

Replace `<script_name>` with the file of the tool you want to run.

---

## Responsible Use

- Run the **port scanner** only against systems you **own** or have **written permission** to test. Unauthorised scanning may be illegal.
- Do not use these tools on real credentials, real logs or systems you do not control unless you are authorised to.

---

## Security Notes and Limitations

- **SHA-256 is a hash, not encryption.** It supports integrity checks. It is not a way to store passwords.
- **The Caesar cipher is not secure.** It is here to teach substitution ciphers only.
- **Checkers are heuristics.** The password, URL and audit tools use simple rules that can miss real threats or flag safe input.
- **Some tools use predefined or simulated data**, so results are demonstrations, not real findings.

---

## Possible Next Steps

- Add sample output for each tool
- Add command-line arguments instead of hard-coded values
- Add basic unit tests
- Add logging and clearer error messages

---

## Disclaimer

These projects are for educational purposes only. They are not production-grade security tools or professional assessments.

## License

Released under the MIT License.

## Author

**Neelkumar Shrimali** — Cybersecurity | Security Monitoring | Python Automation | Information Security

- GitHub: [neel-sh11](https://github.com/neel-sh11)
- LinkedIn: Neel Shrimali
