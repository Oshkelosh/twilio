"""Twilio SMS notification integration."""

from __future__ import annotations

from typing import Any, ClassVar, Dict, List

import httpx
from fastapi import APIRouter
from pydantic import BaseModel, Field, SecretStr

from app.addons.notifications.base import NotificationAddon
from app.addons.notifications.helpers import post_json_webhook
from app.addons.log import info, warning
from app.addons.config_serialization import dump_addon_config


class TwilioConfig(BaseModel):
    account_sid: str = Field(default=..., description="Twilio Account SID")
    auth_token: SecretStr = Field(default=..., description="Twilio Auth Token")
    from_number: str = Field(default=..., description="Twilio sender phone number (E.164)")

    @classmethod
    def config_model(cls):
        return cls


class TwilioAddon(NotificationAddon):
    addon_id: str = "twilio"
    addon_name: str = "Twilio"
    addon_description: str = "Send SMS notifications via Twilio."
    addon_category: str = "notification"
    version: str = "1.0.0"
    is_enabled: bool = False
    supported_channels: ClassVar[list[str]] = ["sms"]

    _config: Dict[str, Any] | None = None
    _account_sid: str | None = None
    _auth_token: str | None = None
    _from_number: str | None = None

    @classmethod
    def config_schema(cls):
        return TwilioConfig

    async def initialize(self, config: dict) -> None:
        validated = self.config_schema()(**config)
        self._config = dump_addon_config(validated)
        self._account_sid = validated.account_sid
        self._auth_token = validated.auth_token.get_secret_value()
        self._from_number = validated.from_number
        self.is_enabled = True
        info("Twilio", "Initialized (from={})", self._from_number)

    async def validate_config(self, config: dict) -> None:
        from app.core.exceptions import ValidationError

        validated = self.config_schema()(**config)
        auth_token = validated.auth_token.get_secret_value()
        if not auth_token:
            return
        async with httpx.AsyncClient(timeout=15.0) as client:
            resp = await client.get(
                f"https://api.twilio.com/2010-04-01/Accounts/{validated.account_sid}.json",
                auth=(validated.account_sid, auth_token),
            )
        if resp.status_code == 401:
            raise ValidationError(message="Invalid auth token — check your credentials")
        if resp.status_code == 403:
            raise ValidationError(
                message="Auth token is valid but missing required permissions: accounts:read"
            )
        if resp.status_code >= 400:
            raise ValidationError(message="Twilio rejected the auth token")

    async def shutdown(self) -> None:
        self._account_sid = None
        self._auth_token = None
        self._from_number = None
        self.is_enabled = False

    async def send_email(
        self,
        to: str,
        subject: str,
        body: str,
        html: bool = False,
    ) -> Dict[str, Any]:
        return self.channel_not_supported("email", to)

    async def send_sms(self, to: str, body: str) -> Dict[str, Any]:
        if not self._account_sid or not self._auth_token or not self._from_number:
            return {"success": False, "message_id": "", "error": "Not configured", "to": to}

        url = f"https://api.twilio.com/2010-04-01/Accounts/{self._account_sid}/Messages.json"
        data = {"To": to, "From": self._from_number, "Body": body}

        try:
            async with httpx.AsyncClient(timeout=15.0) as client:
                resp = await client.post(
                    url,
                    auth=(self._account_sid, self._auth_token),
                    data=data,
                )
                resp.raise_for_status()
                result = resp.json()
                return {
                    "success": True,
                    "message_id": result.get("sid", ""),
                    "status": result.get("status", ""),
                    "to": to,
                }
        except Exception as exc:
            warning("Twilio", "send_sms to={} error: {}", to, exc)
            return {"success": False, "message_id": "", "error": str(exc), "to": to}

    async def send_push(
        self,
        to: str,
        title: str,
        body: str,
        data: Dict[str, Any] | None = None,
    ) -> Dict[str, Any]:
        return self.channel_not_supported("push", to)

    async def send_webhook(self, url: str, payload: Dict[str, Any]) -> Dict[str, Any]:
        result = await post_json_webhook(url, payload)
        if not result.get("success"):
            warning("Twilio", "send_webhook to={} error: {}", url, result.get("error"))
        return result

    def get_routers(self) -> List[APIRouter]:
        return []

    def get_admin_routes(self) -> List[APIRouter]:
        from app.addons.notifications.twilio.routes import admin_router

        return [admin_router]

    def get_admin_templates(self) -> str:
        from pathlib import Path

        return str(Path(__file__).resolve().parent / "templates")

    def get_admin_static(self) -> str:
        from pathlib import Path

        return str(Path(__file__).resolve().parent / "static")
