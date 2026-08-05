#!/usr/bin/env python3
"""
Simple crt.sh subdomain enumerator

Usage:
  python3 subcrt.py example.com
  python3 subcrt.py example.com -o subs.txt
  python3 subcrt.py example.com -q
  python3 subcrt.py example.com --json
"""

import sys
import time
import argparse
import json
import requests
from requests.exceptions import RequestException

def get_subdomains(domain, retries=2, delay=4):
    url = f"https://crt.sh/?q=%.{domain}&output=json"

    for attempt in range(retries + 1):
        try:
            response = requests.get(url, timeout=60)
            response.raise_for_status()
            data = response.json()
            break
        except (RequestException, ValueError) as e:
            if attempt == retries:
                print(f"[!] Failed to query crt.sh after {retries + 1} attempts: {e}", file=sys.stderr)
                return []
            print(f"[!] Attempt {attempt + 1} failed, retrying in {delay}s...", file=sys.stderr)
            time.sleep(delay)

    if not isinstance(data, list):
        print("[!] Unexpected response from crt.sh", file=sys.stderr)
        return []

    subdomains = set()

    for entry in data:
        name = entry.get("name_value", "")
        if not name:
            continue

        for sub in name.splitlines():
            sub = sub.strip().lower()
            if not sub or domain not in sub:
                continue

            if sub.startswith("*."):
                sub = sub[2:]

            subdomains.add(sub)

    return sorted(subdomains)

def main():
    parser = argparse.ArgumentParser(description="Simple crt.sh subdomain enumerator")
    parser.add_argument("domain", help="Target domain")
    parser.add_argument("-o", "--output", help="Save results to a file")
    parser.add_argument("-q", "--quiet", action="store_true", help="Only print subdomains")
    parser.add_argument("--json", action="store_true", help="Output as JSON")
    args = parser.parse_args()

    domain = args.domain.lower().strip()

    if not args.quiet and not args.json:
        print(f"[*] Querying crt.sh for: {domain}")

    subs = get_subdomains(domain)

    if not subs:
        if not args.quiet:
            print("[-] No subdomains found")
        sys.exit(1)

    if args.json:
        print(json.dumps(subs, indent=2))
    else:
        if not args.quiet:
            print(f"[+] Found {len(subs)} unique subdomains\n")
        for sub in subs:
            print(sub)

    if args.output:
        try:
            with open(args.output, "w") as f:
                if args.json:
                    json.dump(subs, f, indent=2)
                else:
                    f.write("\n".join(subs) + "\n")
            if not args.quiet:
                print(f"\n[+] Saved to {args.output}")
        except OSError as e:
            print(f"[!] Failed to write file: {e}", file=sys.stderr)
            sys.exit(1)

if __name__ == "__main__":
    main()
