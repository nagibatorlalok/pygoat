"""Audit the sign-in response from a loopback-only lab service."""

import argparse
import http.client
import json
from pathlib import Path


def audit_headers(headers):
    checks = (
        ("X-Content-Type-Options", "nosniff"),
        ("X-Frame-Options", "deny"),
        ("Referrer-Policy", "same-origin"),
        ("Permissions-Policy", None),
        ("Content-Security-Policy", None),
    )
    results = []
    for name, expected in checks:
        value = headers.get(name)
        if not value:
            status = "missing"
        elif expected and value.strip().lower() != expected:
            status = "review"
        else:
            status = "present"
        results.append({"header": name, "value": value, "status": status})
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("port", type=int)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()

    path = "/login/"
    connection = http.client.HTTPConnection("127.0.0.1", args.port, timeout=5)
    try:
        connection.request("GET", path)
        with connection.getresponse() as response:
            if response.status != 200:
                parser.exit(1, f"Expected HTTP 200, got {response.status}\n")
            report = {
                "target": f"http://127.0.0.1:{args.port}{path}",
                "http_status": response.status,
                "checks": audit_headers(response.headers),
            }
    finally:
        connection.close()

    output = json.dumps(report, indent=2) + "\n"
    args.output.write_text(output, encoding="utf-8")
    print(output, end="")


if __name__ == "__main__":
    main()
