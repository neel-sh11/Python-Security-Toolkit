import argparse
import ipaddress
import socket
import sys
from concurrent.futures import ThreadPoolExecutor
from typing import Dict, List, Optional, Tuple

COMMON_SERVICES: Dict[int, str] = {
    21: "FTP",
    22: "SSH",
    23: "Telnet",
    25: "SMTP",
    53: "DNS",
    80: "HTTP",
    110: "POP3",
    143: "IMAP",
    443: "HTTPS",
    445: "SMB",
    3306: "MySQL",
    3389: "RDP",
    5432: "PostgreSQL",
    8080: "HTTP Alternative",
}

MAX_WORKERS = 200


def parse_ports(ports_arg: Optional[str]) -> Dict[int, str]:
    """Parse a comma-separated port list or range (e.g., '22,80,443' or '20-25')."""
    if not ports_arg:
        return dict(COMMON_SERVICES)

    parsed: Dict[int, str] = {}
    for part in ports_arg.split(","):
        part = part.strip()
        if not part:
            continue
        try:
            if "-" in part:
                start_str, end_str = part.split("-", 1)
                start, end = int(start_str), int(end_str)
                if not (1 <= start <= end <= 65535):
                    raise ValueError
                for port in range(start, end + 1):
                    parsed[port] = COMMON_SERVICES.get(port, "Unknown")
            else:
                port = int(part)
                if not (1 <= port <= 65535):
                    raise ValueError
                parsed[port] = COMMON_SERVICES.get(port, "Unknown")
        except ValueError:
            raise ValueError(f"Invalid port or range: '{part}' (use numbers 1-65535, like 22,80 or 20-25)")

    if not parsed:
        raise ValueError("No valid ports provided.")
    return parsed


def scan_port(target_ip: str, port: int, timeout: float) -> Tuple[bool, Optional[str]]:
    """Attempt a TCP connection to a single port and return (is_open, error_message)."""
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as client:
        client.settimeout(timeout)
        try:
            return client.connect_ex((target_ip, port)) == 0, None
        except OSError as error:
            return False, str(error)


def run_scan(target: str, ports_map: Dict[int, str], timeout: float, workers: int, authorized: bool) -> List[int]:
    """Resolve the target, scan the ports in parallel, and return open port numbers."""
    try:
        target_ip = socket.gethostbyname(target)  # IPv4 only
    except socket.gaierror as error:
        print(f"Error resolving target '{target}': {error}", file=sys.stderr)
        sys.exit(1)

    # Only the local machine can be scanned without confirming permission.
    if not ipaddress.ip_address(target_ip).is_loopback and not authorized:
        print(f"Refusing to scan {target_ip}.", file=sys.stderr)
        print("Only scan systems you own or have written permission to test.", file=sys.stderr)
        print("If you have permission, run again with --i-am-authorized.", file=sys.stderr)
        sys.exit(2)

    print("===== TCP PORT SCANNER =====")
    print("Use only on systems you own or have written permission to test.")
    print(f"Target: {target} ({target_ip})")
    print(f"Timeout: {timeout}s | Ports to scan: {len(ports_map)} | Threads: {workers}\n")

    ports = list(ports_map)
    with ThreadPoolExecutor(max_workers=workers) as pool:
        results = list(pool.map(lambda p: scan_port(target_ip, p, timeout), ports))

    open_ports: List[int] = []
    for port, (is_open, error) in zip(ports, results):
        service = ports_map[port]
        if error:
            print(f"Port {port} ({service}) - ERROR: {error}")
        elif is_open:
            print(f"Port {port} ({service}) - OPEN")
            open_ports.append(port)
        else:
            print(f"Port {port} ({service}) - CLOSED or FILTERED")

    print("\n===== SCAN SUMMARY =====")
    print(f"Total ports scanned: {len(ports_map)}")
    print(f"Open ports: {len(open_ports)}")
    if open_ports:
        print(f"Open port numbers: {open_ports}")
    else:
        print("No open ports detected.")
    print("Scan completed.")

    return open_ports


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Lightweight TCP port scanner for authorized security testing."
    )
    parser.add_argument("-t", "--target", default="127.0.0.1",
                        help="Target IP address or hostname (default: 127.0.0.1)")
    parser.add_argument("-p", "--ports", default=None,
                        help="Comma-separated ports or range, e.g. '22,80,443' or '20-100' (default: common ports)")
    parser.add_argument("--timeout", type=float, default=1.0,
                        help="Socket timeout in seconds (default: 1.0)")
    parser.add_argument("--workers", type=int, default=50,
                        help=f"Number of parallel connections, 1-{MAX_WORKERS} (default: 50)")
    parser.add_argument("--i-am-authorized", action="store_true",
                        help="Confirm you have permission to scan a non-local target")
    return parser


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()

    if args.timeout <= 0:
        parser.error("--timeout must be greater than 0")
    if not 1 <= args.workers <= MAX_WORKERS:
        parser.error(f"--workers must be between 1 and {MAX_WORKERS}")

    try:
        ports_map = parse_ports(args.ports)
    except ValueError as error:
        parser.error(str(error))

    run_scan(args.target, ports_map, args.timeout, args.workers, args.i_am_authorized)


if __name__ == "__main__":
    main()
