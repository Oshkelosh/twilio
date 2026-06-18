"""Minimal unit tests for the twilio addon."""

from app.addons.notifications.twilio.addon import TwilioAddon


def test_addon_identity():
    assert TwilioAddon.addon_id == "twilio"
    assert TwilioAddon.addon_category == "notification"
