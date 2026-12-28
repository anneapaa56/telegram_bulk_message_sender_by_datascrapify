#!/usr/bin/env python3
"""DataScrapify Telegram Bulk Message Sender API client."""
import argparse
import json
import os
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

import requests

API_URL = "https://www.datascrapify.com/api/Tool/TelegramMessageSender"


def timestamp():
    return datetime.now(timezone.utc).isoformat()


def load_recipients(profile_list=None, input_file=None):
    raw = []
    if profile_list:
        raw.extend(profile_list.split(","))
    if input_file:
        p = Path(input_file)
        if not p.is_file():
            raise FileNotFoundError(f"Recipient file not found: {p}")
        raw.extend(p.read_text(encoding="utf-8-sig").splitlines())
    result, seen = [], set()
    for item in raw:
        name = item.strip().lstrip("@")
        if not name or name.startswith("#"):
            continue
        if not re.fullmatch(r"[A-Za-z0-9_]{3,64}", name):
            raise ValueError(f"Invalid username: {item!r}")
        if name.casefold() not in seen:
            seen.add(name.casefold())
            result.append(name)
    if not result:
        raise ValueError("No valid recipient usernames supplied.")
    return result


class DataScrapifyTelegramSender:
    def __init__(self, api_key, timeout=60):
        if not api_key:
            raise ValueError("Set DATASCRAPIFY_API_KEY or pass --api-key.")
        self.session = requests.Session()
        self.session.headers.update({
            "Accept": "application/json",
            "x_api_key": api_key,
        })
        self.timeout = timeout

    def send_campaign(self, camp_name, recipients, message, max_limit,
                      telegram_number, delay=10):
        if not camp_name.strip() or not message.strip() or not telegram_number.strip():
            raise ValueError("Campaign name, message and Telegram number are required.")
        if max_limit < 1 or max_limit > len(recipients):
            raise ValueError("max_limit must be between 1 and recipient count.")
        if delay < 0:
            raise ValueError("delay cannot be negative.")
        params = {
            "camp_name": camp_name,
            "ProfileList": ",".join(recipients),
            "message": message,
            "max_limit": max_limit,
            "Telegram_Number": telegram_number,
            "delay": delay,
        }
        started = timestamp()
        try:
            response = self.session.post(API_URL, params=params, timeout=self.timeout)
            try:
                body = response.json()
            except ValueError:
                body = {"raw_text": response.text}
            ok, status = response.ok, response.status_code
            error = None if ok else f"HTTP {status}"
        except requests.RequestException as exc:
            body, ok, status, error = None, False, None, str(exc)
        return {
            "success": ok,
            "submitted": ok,
            "submitted_at": started,
            "completed_at": timestamp(),
            "http_status": status,
            "campaign": {
                "camp_name": camp_name,
                "Telegram_Number": telegram_number,
                "recipient_count": len(recipients),
                "max_limit": max_limit,
                "delay": delay,
            },
            "error": error,
            "api_response": body,
            "recipient_usernames": recipients,
        }


def save_json(data, filename):
    path = Path(filename)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(
        description="Submit one DataScrapify Telegram message campaign and save its response as JSON."
    )
    parser.add_argument("--api-key", help="Prefer DATASCRAPIFY_API_KEY environment variable.")
    sub = parser.add_subparsers(dest="command", required=True)
    send = sub.add_parser("send", help="Submit one campaign using one registered Telegram account.")
    send.add_argument("--camp-name", required=True)
    send.add_argument("--telegram-number", required=True)
    group = send.add_mutually_exclusive_group(required=True)
    group.add_argument("--profile-list", help="Comma-separated usernames.")
    group.add_argument("--input-file", help="One opted-in username per line.")
    send.add_argument("--message", required=True)
    send.add_argument("--max-limit", type=int, required=True)
    send.add_argument("--delay", type=int, default=10)
    send.add_argument("--output", default="output/campaign_result.json")
    send.add_argument("--timeout", type=int, default=60)
    send.add_argument("--confirm-consent", action="store_true",
                      help="Confirm all recipients explicitly opted in.")
    args = parser.parse_args()

    try:
        if not args.confirm_consent:
            raise ValueError("Add --confirm-consent only if every recipient explicitly opted in.")
        recipients = load_recipients(args.profile_list, args.input_file)
        key = args.api_key or os.getenv("DATASCRAPIFY_API_KEY")
        client = DataScrapifyTelegramSender(key, args.timeout)
        result = client.send_campaign(
            args.camp_name, recipients, args.message, args.max_limit,
            args.telegram_number, args.delay
        )
        save_json(result, args.output)
        print(json.dumps({
            "success": result["success"],
            "http_status": result["http_status"],
            "output_file": args.output,
            "campaign": result["campaign"],
        }, indent=2))
        return 0 if result["success"] else 1
    except (ValueError, FileNotFoundError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
