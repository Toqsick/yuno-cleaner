"""
Telegram Helper — verschickt Nachrichten ueber die Bot-API.
Nutzt nur die Standardbibliothek (urllib), keine externen Pakete noetig.

Konfiguration (config.env oder Umgebungsvariablen):
    TELEGRAM_BOT_TOKEN   Token von @BotFather (z.B. fuer @OlympAgentBot)
    TELEGRAM_CHAT_ID     Ziel-Chat (z.B. deine User-ID 7222661188)

Vorteil: laeuft SOFORT, unabhaengig von Discord/GCP. Damit funktioniert
das Morning-Briefing schon, bevor der Voice-Stack final konfiguriert ist.
"""
import os
import json
import urllib.request
import urllib.parse
import urllib.error


def _get_credentials():
    """Liest Token + Chat-ID aus der Umgebung. Returns (token, chat_id) oder (None, None)."""
    token = os.getenv("TELEGRAM_BOT_TOKEN")
    chat_id = os.getenv("TELEGRAM_CHAT_ID")
    if not token or token == "your_telegram_bot_token_here":
        return None, None
    if not chat_id:
        return None, None
    return token, chat_id


def is_configured():
    """True, wenn Token + Chat-ID gesetzt sind."""
    token, chat_id = _get_credentials()
    return bool(token and chat_id)


def send_telegram(text, parse_mode="Markdown", chat_id=None):
    """
    Sendet eine Textnachricht an Telegram.

    Args:
        text:       Nachrichtentext (max ~4096 Zeichen; laengeres wird gekuerzt).
        parse_mode: "Markdown", "HTML" oder None (Klartext).
        chat_id:    Optionales Override des Ziel-Chats.

    Returns:
        (ok, info): (True, message_id) bei Erfolg, sonst (False, fehlertext).
    """
    token, default_chat = _get_credentials()
    if not token:
        return False, "TELEGRAM_BOT_TOKEN / TELEGRAM_CHAT_ID nicht gesetzt."

    target = chat_id or default_chat

    # Telegram-Limit: 4096 Zeichen pro Nachricht
    if len(text) > 4000:
        text = text[:3990] + "\n… (gekuerzt)"

    url = f"https://api.telegram.org/bot{token}/sendMessage"
    payload = {
        "chat_id": target,
        "text": text,
        "disable_web_page_preview": True,
    }
    if parse_mode:
        payload["parse_mode"] = parse_mode

    data = urllib.parse.urlencode(payload).encode("utf-8")

    try:
        req = urllib.request.Request(url, data=data, method="POST")
        with urllib.request.urlopen(req, timeout=15) as resp:
            result = json.loads(resp.read().decode("utf-8"))
        if result.get("ok"):
            return True, result["result"]["message_id"]
        return False, result.get("description", "Unbekannter Telegram-Fehler")
    except urllib.error.HTTPError as e:
        # Bei Markdown-Parse-Fehlern: Retry als Klartext
        body = e.read().decode("utf-8", errors="replace")
        if parse_mode and "can't parse entities" in body.lower():
            return send_telegram(text, parse_mode=None, chat_id=target)
        return False, f"HTTP {e.code}: {body[:200]}"
    except Exception as e:
        return False, f"Netzwerkfehler: {e}"


if __name__ == "__main__":
    # Standalone-Test
    print(f"Telegram konfiguriert: {is_configured()}")
    if is_configured():
        ok, info = send_telegram("🧪 Test von Yuno: Telegram-Helper laeuft! (≧◡≦)")
        print(f"Gesendet: {ok} ({info})")
    else:
        print("Setze TELEGRAM_BOT_TOKEN und TELEGRAM_CHAT_ID in config.env / env.")
