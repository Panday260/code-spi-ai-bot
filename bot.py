"""
CODE SPI - Apna AI Telegram Bot (FREE)

Ye bot Telegram par message leta hai, Gemini AI se jawab lata hai,
aur wapas chat mein bhej deta hai. Hindi mein sawaal, Hindi mein jawab!

Secrets code mein KABHI mat likho. Ye environment variables se aate hain:
  BOT_TOKEN       -> BotFather se mila Telegram bot token
  GEMINI_API_KEY  -> Google AI Studio se mili free API key

Optional:
  GEMINI_MODEL    -> default: gemini-4-hydrogen (free tier par available)
  PORT            -> Render khud deta hai (default 10000)
  WEBHOOK_URL     -> apna public URL; Render par RENDER_EXTERNAL_URL
                     apne aap mil jata hai, isliye wahan kuch nahi dalna.
  WEBHOOK_SECRET  -> webhook ki extra suraksha ke liye koi bhi secret shabd

Chalane ke 2 tareeke:
  1. Render (free web service): WEBHOOK mode. Bot khud apna webhook
     set kar leta hai aur /health par "ok" jawab deta hai.
  2. Apne computer par test: WEBHOOK_URL na ho toh POLLING mode
     chal jata hai. Bas BOT_TOKEN aur GEMINI_API_KEY set karke
     `python bot.py` chalao.
"""

import json
import os
import threading
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

# ---------------------------------------------------------------- settings
BOT_TOKEN = os.environ.get("BOT_TOKEN", "")
GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY", "")
GEMINI_MODEL = os.environ.get("GEMINI_MODEL", "gemini-4-hydrogen")
PORT = int(os.environ.get("PORT", "10000"))
WEBHOOK_SECRET = os.environ.get("WEBHOOK_SECRET", "")
# Render apna public URL is variable mein deta hai.
PUBLIC_URL = os.environ.get("WEBHOOK_URL") or os.environ.get(
    "RENDER_EXTERNAL_URL", ""
)

TELEGRAM_API = "https://api.telegram.org/bot{token}/{method}"

SYSTEM_INSTRUCTION = (
    "Tum ek dostana AI assistant ho jo Telegram par jawab deta hai. "
    "User jis bhasha mein likhe, usi bhasha mein jawab do. "
    "Agar user Hindi (Devanagari ya Roman Hinglish) mein likhe, "
    "toh jawab bhi aasan Hindi/Hinglish mein do. "
    "Jawab chhota, saaf aur kaam ka rakho. "
    "Agar koi cheez pakki taur par nahi pata, toh saaf bol do."
)

START_MESSAGE = (
    "Namaste! Main tumhara AI dost hoon. 🤖\n"
    "Mujhse kuch bhi poochho — padhai, caption, coding sawaal, "
    "ya time table. Hindi mein likhoge toh Hindi mein jawab dunga!"
)

HELP_MESSAGE = (
    "Bas apna sawaal likh kar bhej do, main jawab dunga.\n"
    "/start — bot shuru karo\n"
    "/help — ye madad wala message"
)

ERROR_MESSAGE = (
    "Maaf karo, abhi jawab nahi de pa raha. "
    "Ho sakta hai aaj ki free AI limit khatam ho gayi ho. "
    "Thodi der baad phir try karo. 🙏"
)


# ------------------------------------------------------------------- AI hissa
def ask_gemini(user_text, client=None):
    """Gemini AI se jawab lao. client test ke liye bahar se diya ja sakta hai."""
    if client is None:
        from google import genai  # google-genai SDK

        client = genai.Client(api_key=GEMINI_API_KEY)

    prompt = SYSTEM_INSTRUCTION + "\n\nUser ka message:\n" + user_text
    response = client.models.generate_content(
        model=GEMINI_MODEL,
        contents=prompt,
    )
    answer = (getattr(response, "text", "") or "").strip()
    return answer or ERROR_MESSAGE


# -------------------------------------------------------------- Telegram hissa
def telegram_call(method, payload, token=None):
    """Telegram Bot API ko HTTPS request bhejo."""
    url = TELEGRAM_API.format(token=token or BOT_TOKEN, method=method)
    data = json.dumps(payload).encode("utf-8")
    request = urllib.request.Request(
        url, data=data, headers={"Content-Type": "application/json"}
    )
    with urllib.request.urlopen(request, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def split_message(text, limit=4000):
    """Telegram ek message mein 4096 character se zyada nahi leta."""
    parts = []
    while len(text) > limit:
        cut = text.rfind("\n", 0, limit)
        if cut <= 0:
            cut = limit
        parts.append(text[:cut])
        text = text[cut:].lstrip("\n")
    if text:
        parts.append(text)
    return parts


def send_message(chat_id, text):
    for part in split_message(text):
        telegram_call("sendMessage", {"chat_id": chat_id, "text": part})


def handle_update(update, send=None, ai=None):
    """Ek Telegram update ko samjho aur jawab bhejo.

    send/ai test ke liye bahar se diye ja sakte hain (mock).
    """
    send = send or send_message
    ai = ai or ask_gemini

    message = update.get("message") or {}
    chat = message.get("chat") or {}
    chat_id = chat.get("id")
    text = (message.get("text") or "").strip()

    if chat_id is None or not text:
        return  # photo/sticker wagera par bot chup rahega

    if text.startswith("/start"):
        send(chat_id, START_MESSAGE)
    elif text.startswith("/help"):
        send(chat_id, HELP_MESSAGE)
    elif text.startswith("/"):
        send(chat_id, "Ye command mujhe nahi aati. /help likho ya seedha sawaal poochho.")
    else:
        try:
            answer = ai(text)
        except Exception as exc:  # AI limit/network error par bot band na ho
            print("AI error:", exc)
            answer = ERROR_MESSAGE
        send(chat_id, answer)


# --------------------------------------------------------- webhook (Render)
class WebhookHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        # Health check: Render/browser se kholo toh "ok" dikhega.
        if self.path in ("/", "/health"):
            body = b"ok - AI Telegram Bot chal raha hai"
            self.send_response(200)
            self.send_header("Content-Type", "text/plain; charset=utf-8")
            self.end_headers()
            self.wfile.write(body)
        else:
            self.send_response(404)
            self.end_headers()

    def do_POST(self):
        if self.path != "/webhook":
            self.send_response(404)
            self.end_headers()
            return

        if WEBHOOK_SECRET:
            secret = self.headers.get("X-Telegram-Bot-Api-Secret-Token", "")
            if secret != WEBHOOK_SECRET:
                self.send_response(403)
                self.end_headers()
                return

        length = int(self.headers.get("Content-Length", 0))
        raw = self.rfile.read(length) if length else b"{}"
        # Telegram ko turant 200 bol do, jawab peeche se bhejo,
        # taaki AI ke jawab mein der ho toh Telegram dobara na bheje.
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"ok")

        try:
            update = json.loads(raw.decode("utf-8"))
        except (ValueError, UnicodeDecodeError):
            return
        threading.Thread(
            target=handle_update, args=(update,), daemon=True
        ).start()

    def log_message(self, *args):
        pass  # faltu logs band


def run_webhook():
    webhook_url = PUBLIC_URL.rstrip("/") + "/webhook"
    payload = {"url": webhook_url}
    if WEBHOOK_SECRET:
        payload["secret_token"] = WEBHOOK_SECRET
    result = telegram_call("setWebhook", payload)
    print("Webhook set:", webhook_url, "->", result.get("ok"))

    server = ThreadingHTTPServer(("0.0.0.0", PORT), WebhookHandler)
    print(f"Bot webhook mode mein port {PORT} par chal raha hai...")
    server.serve_forever()


# ---------------------------------------------------------- polling (local)
def run_polling():
    print("Bot polling mode mein chal raha hai (band karne ke liye Ctrl+C)...")
    offset = 0
    while True:
        try:
            result = telegram_call(
                "getUpdates", {"offset": offset, "timeout": 30}
            )
            for update in result.get("result", []):
                offset = update["update_id"] + 1
                handle_update(update)
        except KeyboardInterrupt:
            print("Bot band.")
            break
        except Exception as exc:
            print("Polling error:", exc)


def main():
    missing = [
        name
        for name, value in (
            ("BOT_TOKEN", BOT_TOKEN),
            ("GEMINI_API_KEY", GEMINI_API_KEY),
        )
        if not value
    ]
    if missing:
        raise SystemExit(
            "Ye environment variable set nahi hain: "
            + ", ".join(missing)
            + "\nREADME padho — token/key code mein mat likho, "
            "hosting ki setting mein dalo."
        )

    if PUBLIC_URL:
        run_webhook()  # Render par yahi chalega
    else:
        run_polling()  # apne computer par test ke liye


if __name__ == "__main__":
    main()
