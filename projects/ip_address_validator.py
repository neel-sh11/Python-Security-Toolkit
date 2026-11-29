import ipaddress


def classify(ip):
    """Return a specific address type. Order matters: check special types first."""
    if ip.is_loopback:
        return "Loopback (this device only)"
    if ip.is_link_local:
        return "Link-local (automatic local address)"
    if ip.is_multicast:
        return "Multicast"
    if ip.is_unspecified:
        return "Unspecified (0.0.0.0 or ::)"
    if ip.is_reserved:
        return "Reserved"
    if ip.is_private:
        return "Private (not routable on the public internet)"
    if ip.is_global:
        return "Public (globally routable)"
    return "Special-purpose (for example shared address space)"


def main():
    print("===== IP ADDRESS VALIDATOR =====")
    ip_input = input("Enter an IPv4 or IPv6 address: ").strip()

    try:
        ip = ipaddress.ip_address(ip_input)
    except ValueError:
        print("\nInvalid IP address!")
        print("Please enter a valid IPv4 or IPv6 address.")
        return

    print("\n===== IP INFORMATION =====")
    print("IP Address:", ip)
    print("Version: IPv" + str(ip.version))

    # An IPv4 address written inside IPv6 (::ffff:a.b.c.d) is judged by its IPv4 part
    mapped = getattr(ip, "ipv4_mapped", None)
    if mapped is not None:
        print("IPv4-mapped IPv6 address, embedded IPv4:", mapped)
        ip = mapped

    print("Address Type:", classify(ip))
    print("Valid IP Address: Yes")


if __name__ == "__main__":
    main()
