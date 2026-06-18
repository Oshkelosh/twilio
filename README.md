# Twilio (`twilio`)

Send SMS notifications via the Twilio Messages API.

## Overview

| | |
|---|---|
| Addon ID | `twilio` |
| Category | notification |
| Channels | sms |
| Version | 1.0.0 |
| Category guide | [../README.md](../README.md) |

Only **one** notification provider per channel can be active at a time.

## Enable and configure

1. Install this package under `app/addons/notifications/twilio/`
2. Open **Admin → Notifications → Twilio** at `/admin/notifications/twilio`
3. Enter Account SID, Auth Token, and sender number
4. Enable the provider checkbox and save

## Configuration schema

| Field | Type | Description |
|-------|------|-------------|
| `account_sid` | string | Twilio Account SID |
| `auth_token` | secret | Twilio Auth Token |
| `from_number` | string | Twilio phone number in E.164 format (e.g. `+15551234567`) |

Secrets are stored in `addon_configs`, not in `.env`.

## Routes

### Admin

| Method | Path | Description |
|--------|------|-------------|
| GET | `/admin/notifications/twilio` | Config form |
| POST | `/admin/notifications/twilio/save` | Save config |

### Public API

None — core calls `send_sms()` when SMS templates and recipient phone are available.

## Provider setup

1. Create a [Twilio](https://www.twilio.com/) account.
2. Buy or verify a phone number under **Phone Numbers**.
3. Copy **Account SID** and **Auth Token** from the console dashboard.
4. Use the purchased number as **From Number** (E.164 with country code).
5. Enable the addon in admin.

Uses `POST /2010-04-01/Accounts/{AccountSid}/Messages.json` with HTTP Basic auth.

Email and push are not supported.

## Package layout

```
twilio/
├── README.md
├── addon.py
├── routes.py
└── templates/
    └── twilio_config.html
```

## See also

- [Notification addon development](../README.md)
- [Oshkelosh addon guide](../../README.md)
