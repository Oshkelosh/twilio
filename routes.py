"""Twilio addon routes."""

from __future__ import annotations

from typing import Any

from app.addons.notifications.shared_routes import build_notification_routers


def _parse_twilio_config_form(form: Any) -> tuple[dict[str, Any], bool]:
    return (
        {
            "account_sid": form.get("account_sid", ""),
            "auth_token": form.get("auth_token", ""),
            "from_number": form.get("from_number", ""),
        },
        form.get("is_enabled") == "on",
    )


admin_router, jinja_env = build_notification_routers(
    "twilio",
    template_name="twilio_config.html",
    page_title="Twilio Settings",
    secret_keys=("auth_token",),
    parse_config_form=_parse_twilio_config_form,
)
