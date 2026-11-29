import ipaddress
import re
from urllib.parse import urlparse

SUSPICIOUS_WORDS = ["login", "verify", "account", "update", "secure", "banking", "password", "confirm"]
BRANDS = ["paypal", "google", "microsoft", "apple", "amazon", "facebook", "netflix", "instagram", "whatsapp"]
URL_SHORTENERS = {"bit.ly", "tinyurl.com", "t.co", "goo.gl", "ow.ly", "is.gd", "buff.ly", "cutt.ly", "rebrand.ly"}
SECOND_LEVELS = {"co", "com", "org", "net", "gov", "edu", "ac"}
DANGEROUS_SCHEMES = ("javascript:", "data:", "vbscript:")


def defang(url):
    """Make a URL safe to display so it cannot be clicked by accident."""
    return url.replace("http", "hxxp", 1).replace(".", "[.]")


def registrable_domain(hostname):
    """Rough 'real' domain: last two labels (three for names like example.co.uk)."""
    labels = hostname.split(".")
    if len(labels) >= 3 and len(labels[-1]) == 2 and labels[-2] in SECOND_LEVELS:
        return ".".join(labels[-3:])
    return ".".join(labels[-2:])


def is_ip_like(hostname):
    """True for normal IPs and tricky forms such as 2130706433 or 0x7f000001."""
    try:
        ipaddress.ip_address(hostname)
        return True
    except ValueError:
        return bool(re.fullmatch(r"\d+|0x[0-9a-f]+", hostname))


def analyze_url(url):
    """Return (score, warnings, hostname). Raises ValueError for unparseable URLs."""
    score = 0
    warnings = []

    if url.lower().startswith(DANGEROUS_SCHEMES):
        return 5, ["Dangerous URL scheme (can run code or embed content)."], None

    if "://" not in url:
        url = "https://" + url
    parsed = urlparse(url)
    hostname = parsed.hostname
    if not hostname:
        raise ValueError("No valid hostname found.")
    port = parsed.port  # raises ValueError for an invalid port

    if parsed.scheme.lower() != "https":
        score += 2
        warnings.append("URL does not use HTTPS.")

    if "@" in parsed.netloc:
        score += 2
        warnings.append("URL contains '@' - the real destination is the part AFTER it.")
        if "." in parsed.netloc.rsplit("@", 1)[0]:
            score += 2
            warnings.append("The text before '@' looks like a website name, which can fool readers.")

    if is_ip_like(hostname):
        score += 2
        warnings.append("URL uses an IP address as hostname.")
    else:
        tokens = re.split(r"[.\-]", hostname)
        real_domain = registrable_domain(hostname)
        real_label = real_domain.split(".")[0]

        for brand in BRANDS:
            if brand in tokens and real_label != brand:
                score += 3
                warnings.append(f"Brand name '{brand}' appears, but the real domain is '{real_domain}'.")
                break

        found = [w for w in SUSPICIOUS_WORDS if w in tokens]
        if found:
            score += min(len(found), 3)
            warnings.append("Suspicious keywords in hostname: " + ", ".join(found))

        if "xn--" in hostname:
            score += 2
            warnings.append("Punycode hostname (may imitate another site with look-alike characters).")
        if len(hostname.split(".")) > 4:
            score += 1
            warnings.append("Unusually many subdomains.")
        if hostname.count("-") >= 3:
            score += 1
            warnings.append("Hostname contains many hyphens.")
        if hostname in URL_SHORTENERS:
            score += 1
            warnings.append("URL shortener - the final destination is hidden.")

    if port not in (None, 80, 443):
        score += 1
        warnings.append(f"Non-standard port: {port}.")

    path_and_query = (parsed.path + " " + parsed.query).lower()
    path_words = [w for w in SUSPICIOUS_WORDS if w in path_and_query]
    if len(path_words) >= 2:
        score += 1
        warnings.append("Several suspicious keywords in the path: " + ", ".join(path_words))

    if re.search(r"https?://", parsed.path + "?" + parsed.query, re.IGNORECASE):
        score += 1
        warnings.append("Contains another URL (possible redirect).")
    if url.count("%") >= 3:
        score += 1
        warnings.append("Many percent-encoded characters (can hide the real address).")
    if len(url) > 100:
        score += 1
        warnings.append("Unusually long URL.")

    return score, warnings, hostname


def main():
    print("===== SUSPICIOUS URL CHECKER =====")
    print("This tool only analyses the text. It never opens the URL.")
    url = input("Enter a URL to check: ").strip()
    if not url:
        print("Error: URL cannot be empty.")
        return

    try:
        score, warnings, hostname = analyze_url(url)
    except ValueError as error:
        print(f"\nInvalid URL: {error}")
        return

    print("\n===== URL SECURITY REPORT =====")
    print("URL (defanged):", defang(url))
    print("Hostname:", hostname or "n/a")
    print("Risk Score:", score)

    if warnings:
        print("\nWarnings:")
        for warning in warnings:
            print("-", warning)
    else:
        print("\nNo suspicious patterns detected.")

    print("\n===== FINAL ASSESSMENT =====")
    if score >= 4:
        print("HIGH RISK: Suspicious URL patterns detected.")
    elif score >= 2:
        print("MEDIUM RISK: Review this URL carefully.")
    else:
        print("LOW RISK: Few suspicious patterns detected.")
    print("Note: LOW does not mean safe. This is a simple rule-based check.")
    print("\nAnalysis completed.")


if __name__ == "__main__":
    main()
