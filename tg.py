"""Tiny Telegram Bot API client."""
import html
import logging
import time

import requests

log = logging.getLogger("tg")


class Telegram:
    def __init__(self, token):
        self.base = f"https://api.telegram.org/bot{token}/"
        self.session = requests.Session()

    def call(self, method, _timeout=20, **params):
        """Return the API result, or None on failure (errors are logged)."""
        params = {k: v for k, v in params.items() if v is not None}
        for _ in range(2):
            try:
                data = self.session.post(self.base + method, json=params, timeout=_timeout).json()
            except (requests.RequestException, ValueError) as e:
                # never log the exception text: it contains the URL with the token
                log.warning("%s: network error (%s)", method, type(e).__name__)
                return None
            if data.get("ok"):
                return data.get("result")
            wait = data.get("parameters", {}).get("retry_after")
            if wait and wait <= 10:
                time.sleep(wait)
                continue
            log.warning("%s failed: %s", method, data.get("description"))
            return None
        return None


def btn(text, data):
    return {"text": text, "callback_data": data}


def markup(rows):
    return {"inline_keyboard": rows}


def name_of(user):
    return html.escape((user.get("first_name") or "Player")[:20])
