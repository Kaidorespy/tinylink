#!/usr/bin/env python3
"""
ngrok_sync.py - Auto-sync ngrok tunnel URL to TinyLink

Queries ngrok's local API and updates TinyLink's target URL.
Run this after starting ngrok to keep TinyLink pointing at your tunnel.

Usage:
    python ngrok_sync.py                    # One-shot update
    python ngrok_sync.py --watch            # Continuous sync every 10s
    python ngrok_sync.py --watch --interval 5  # Custom interval
"""

import argparse
import json
import os
import sys
import time
import urllib.request
import urllib.error

# Configuration - override with env vars or args
NGROK_API = os.environ.get('NGROK_API', 'http://127.0.0.1:4040/api/tunnels')
TINYLINK_URL = os.environ.get('TINYLINK_URL', 'http://localhost:3000')
ADMIN_PASSWORD = os.environ.get('ADMIN_PASSWORD', 'changeme')


def get_ngrok_url():
    """Fetch the public URL from ngrok's local API."""
    try:
        with urllib.request.urlopen(NGROK_API, timeout=5) as response:
            data = json.loads(response.read().decode())
            tunnels = data.get('tunnels', [])

            # Prefer HTTPS tunnel
            for tunnel in tunnels:
                if tunnel.get('proto') == 'https':
                    return tunnel.get('public_url')

            # Fall back to first tunnel
            if tunnels:
                return tunnels[0].get('public_url')

            return None
    except urllib.error.URLError as e:
        print(f"Error: Cannot connect to ngrok API at {NGROK_API}")
        print(f"       Make sure ngrok is running with 'ngrok http <port>'")
        return None
    except json.JSONDecodeError:
        print("Error: Invalid response from ngrok API")
        return None


def update_tinylink(url):
    """Update TinyLink's target URL via API."""
    endpoint = f"{TINYLINK_URL.rstrip('/')}/api/url"

    data = json.dumps({'url': url}).encode('utf-8')
    req = urllib.request.Request(
        endpoint,
        data=data,
        headers={
            'Content-Type': 'application/json',
            'X-Admin-Password': ADMIN_PASSWORD
        },
        method='POST'
    )

    try:
        with urllib.request.urlopen(req, timeout=5) as response:
            result = json.loads(response.read().decode())
            return result.get('success', False)
    except urllib.error.HTTPError as e:
        if e.code == 401:
            print("Error: Invalid admin password")
        else:
            print(f"Error: HTTP {e.code} from TinyLink")
        return False
    except urllib.error.URLError as e:
        print(f"Error: Cannot connect to TinyLink at {TINYLINK_URL}")
        print(f"       Make sure TinyLink is running")
        return False


def sync_once():
    """Perform a single sync operation."""
    ngrok_url = get_ngrok_url()
    if not ngrok_url:
        return False

    print(f"Found ngrok URL: {ngrok_url}")

    if update_tinylink(ngrok_url):
        print(f"Updated TinyLink target to: {ngrok_url}")
        return True
    else:
        print("Failed to update TinyLink")
        return False


def watch(interval):
    """Continuously sync ngrok URL to TinyLink."""
    print(f"Watching ngrok... (syncing every {interval}s, Ctrl+C to stop)")
    last_url = None

    while True:
        ngrok_url = get_ngrok_url()

        if ngrok_url and ngrok_url != last_url:
            print(f"\nNew ngrok URL detected: {ngrok_url}")
            if update_tinylink(ngrok_url):
                print(f"Updated TinyLink target")
                last_url = ngrok_url
            else:
                print("Failed to update TinyLink")

        time.sleep(interval)


def main():
    parser = argparse.ArgumentParser(
        description='Sync ngrok tunnel URL to TinyLink'
    )
    parser.add_argument(
        '--watch', '-w',
        action='store_true',
        help='Continuously watch and sync'
    )
    parser.add_argument(
        '--interval', '-i',
        type=int,
        default=10,
        help='Watch interval in seconds (default: 10)'
    )
    parser.add_argument(
        '--tinylink', '-t',
        default=TINYLINK_URL,
        help=f'TinyLink URL (default: {TINYLINK_URL})'
    )
    parser.add_argument(
        '--password', '-p',
        default=ADMIN_PASSWORD,
        help='Admin password (or set ADMIN_PASSWORD env var)'
    )

    args = parser.parse_args()

    # Update globals from args
    global TINYLINK_URL, ADMIN_PASSWORD
    TINYLINK_URL = args.tinylink
    ADMIN_PASSWORD = args.password

    if args.watch:
        try:
            watch(args.interval)
        except KeyboardInterrupt:
            print("\nStopped watching")
    else:
        success = sync_once()
        sys.exit(0 if success else 1)


if __name__ == '__main__':
    main()
