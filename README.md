<div align="center">

# DataScrapify – Telegram Bulk Message Sender

**Python API Client · JSON Response Export · Multi-Account Campaign Support**

[![Python](https://img.shields.io/badge/Python-3.9%2B-blue)](https://www.python.org/)
[![API](https://img.shields.io/badge/DataScrapify-API-orange)](https://www.datascrapify.com/)
[![Output](https://img.shields.io/badge/Output-JSON-green)](https://www.json.org/)

</div>

## Overview

This project submits a Telegram bulk message sending with multi account  campaign through the DataScrapify
[DataScrapify – Telegram Bulk Message Sender](https://www.datascrapify.com/product/Telegram-Bulk-Message-Sender) API and saves the HTTP/API response as a JSON file.

Each request uses one `Telegram_Number`. For multiple registered accounts,
run a separate command for each account with its own campaign name and intended
recipient list. The supplied API documentation does not describe automatic
account rotation, recipient splitting, or concurrent execution; this client
does not implement those behaviours.

**Responsible use:** contact only people who explicitly opted in to receive
your messages. Do not use this client for unsolicited spam or harassment.
Respect Telegram rules, applicable privacy laws, opt-outs, and rate limits.

## Features

- Submit a campaign using the `TelegramMessageSender` endpoint.
- Read usernames from a comma-separated parameter or text file.
- Specify the registered Telegram account for each request.
- Pass campaign name, message, maximum limit, and delay.
- Save the API response and request summary as formatted JSON.
- Handle HTTP errors and non-JSON response bodies.
- Keep the API key in an environment variable rather than source code.

## Requirements

- Python 3.9+
- DataScrapify account and API key
- Telegram account registered with DataScrapify
- Recipient usernames for people who have explicitly opted in

## Installation

```bash
python -m venv .venv
```

Activate the environment:

**Windows**
```bat
.venv\Scripts\activate
```

**macOS / Linux**
```bash
source .venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

## API key and Telegram account setup

1. Sign in at [DataScrapify](https://www.datascrapify.com/).
2. Get your API key from [My Profile](https://datascrapify.com/user/myprofile).
3. Register the Telegram account at
   [Telegram Account Registration](https://www.datascrapify.com/user/TelegramAuth).

Set the API key:

**Windows CMD**
```bat
set DATASCRAPIFY_API_KEY=YOUR_API_KEY
```

**PowerShell**
```powershell
$env:DATASCRAPIFY_API_KEY="YOUR_API_KEY"
```

**macOS / Linux**
```bash
export DATASCRAPIFY_API_KEY="YOUR_API_KEY"
```

Do not commit real API keys or private recipient lists to source control.

## Usage

### Comma-separated usernames

```bash
python telegram_message_sender.py send ^
  --camp-name "optin_campaign_001" ^
  --telegram-number "812" ^
  --profile-list "username1,username2" ^
  --message "Hello! This is the update you requested." ^
  --max-limit 2 ^
  --delay 10 ^
  --output "output/campaign_001.json" ^
  --confirm-consent
```

For macOS/Linux, replace `^` with `\`, or run the command on one line.

### Read usernames from a file

Create `recipients.txt` with one opted-in username per line:

```text
username1
username2
username3
```

Then run:

```bash
python telegram_message_sender.py send \
  --camp-name "optin_campaign_002" \
  --telegram-number "812" \
  --input-file recipients.txt \
  --message "Hello! Here is the update you subscribed to." \
  --max-limit 3 \
  --delay 10 \
  --output "output/campaign_002.json" \
  --confirm-consent
```

The client strips an optional `@`, ignores blank lines and comment lines
(starting with `#`), and removes duplicate usernames. It performs basic
username-format validation; the API determines whether recipients are valid
and reachable.

### Multi-account usage

Run a separate command for each registered account. Use a distinct campaign
name and a recipient list appropriate to that account.

**Account 1**
```bash
python telegram_message_sender.py send --camp-name "account_812" \
  --telegram-number "812" --profile-list "username1,username2" \
  --message "Your requested update" --max-limit 2 --delay 10 \
  --output "output/account_812.json" --confirm-consent
```

**Account 2**
```bash
python telegram_message_sender.py send --camp-name "account_813" \
  --telegram-number "813" --profile-list "username3,username4" \
  --message "Your requested update" --max-limit 2 --delay 10 \
  --output "output/account_813.json" --confirm-consent
```

The account numbers are examples. This is separate, manual submission—not
automatic account rotation, load balancing, or concurrent sending.

## Parameters

| Parameter | Required | Description |
|---|---:|---|
| `--camp-name` | Yes | Campaign identifier |
| `--telegram-number` | Yes | Registered Telegram account number |
| `--profile-list` | One of two | Comma-separated usernames |
| `--input-file` | One of two | Text file with one username per line |
| `--message` | Yes | Message content |
| `--max-limit` | Yes | Maximum limit passed to API |
| `--delay` | No | Delay value passed to API; default `10` |
| `--output` | No | JSON path; default `output/campaign_result.json` |
| `--timeout` | No | HTTP timeout seconds; default `60` |
| `--api-key` | No | API key; environment variable preferred |
| `--confirm-consent` | Yes | Confirms all recipients opted in |

The API example does not specify the units or exact server-side behaviour of
`max_limit` or `delay`. This client passes those values through as provided.

## Python module usage

```python
import os
from telegram_message_sender import DataScrapifyTelegramSender, load_recipients, save_json

client = DataScrapifyTelegramSender(os.environ["DATASCRAPIFY_API_KEY"])
users = load_recipients(profile_list="username1,username2")

result = client.send_campaign(
    camp_name="python_campaign_001",
    recipients=users,
    message="Hello! This is the update you requested.",
    max_limit=2,
    telegram_number="812",
    delay=10,
)
save_json(result, "output/python_campaign_001.json")
print(result)
```

Use only for recipients who explicitly opted in.

## API details

**Endpoint**
```http
POST https://www.datascrapify.com/api/Tool/TelegramMessageSender
```

**Headers**
```http
Accept: application/json
x_api_key: YOUR_API_KEY
```

**Query parameters**

| API parameter | Description |
|---|---|
| `camp_name` | Campaign name |
| `ProfileList` | Comma-separated usernames |
| `message` | Message text |
| `max_limit` | Maximum limit supplied to API |
| `Telegram_Number` | Registered account number |
| `delay` | Delay value supplied to API |

The Python `requests` library URL-encodes query parameter values.

## JSON output

The output file includes submission metadata and the API response. Example
structure (API response fields below are illustrative, not a documented schema):

```json
{
  "success": true,
  "submitted": true,
  "submitted_at": "2026-12-28T12:00:00+00:00",
  "completed_at": "2026-12-28T12:00:01+00:00",
  "http_status": 200,
  "campaign": {
    "camp_name": "optin_campaign_001",
    "Telegram_Number": "812",
    "recipient_count": 2,
    "max_limit": 2,
    "delay": 10
  },
  "error": null,
  "api_response": {
    "example": "Actual response returned by API"
  },
  "recipient_usernames": ["username1", "username2"]
}
```

A successful HTTP submission is not proof that every message was delivered
or read. The supplied API documentation does not describe a delivery-status
or result-retrieval endpoint.

## How it works

1. Reads usernames from the CLI or a text file.
2. Cleans `@` prefixes, blank lines, comments, and duplicates.
3. Validates required parameters and requires consent confirmation.
4. Sends one POST request using one `Telegram_Number`.
5. Parses JSON, or stores raw response text if the body is not JSON.
6. Saves the request summary and API response to the selected JSON file.

## Troubleshooting

- **Missing API key:** set `DATASCRAPIFY_API_KEY` or pass `--api-key`.
- **HTTP error:** inspect `http_status`, `error`, and `api_response` in JSON.
- **Connection error:** verify connectivity and retry only after checking service status.
- **Account issue:** confirm the `Telegram_Number` is registered with DataScrapify.
- **Username issue:** verify spelling and the format accepted by the API.
- **Non-JSON response:** raw text is stored at `api_response.raw_text`.
- **Consent flag error:** use `--confirm-consent` only after verifying opt-in.

## Responsible use

- Message only people who explicitly requested or consented to the messages.
- Do not use scraped, purchased, or unsolicited recipient lists.
- Honour opt-outs and maintain a suppression list.
- Avoid repetitive messages and respect platform limits.
- Protect API keys, account identifiers, messages, and recipient lists.

## Product

[DataScrapify – Telegram Bulk Message Sender](https://www.datascrapify.com/product/Telegram-Bulk-Message-Sender)

## License

Use this client in accordance with DataScrapify API terms and applicable laws.
