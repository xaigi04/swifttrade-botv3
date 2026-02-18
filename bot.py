import os, logging
from datetime import datetime
from flask import Flask, request, jsonify
import requests

BOT_TOKEN   = os.environ.get("BOT_TOKEN",   "WKLEJ_TOKEN")
CHAT_ID     = os.environ.get("CHAT_ID",     "WKLEJ_CHAT_ID")
WEBHOOK_KEY = os.environ.get("WEBHOOK_KEY", "WKLEJ_HASLO")
PORT        = int(os.environ.get("PORT", 5000))

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
log = logging.getLogger(__name__)
app = Flask(__name__)

def send_telegram(text):
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    try:
        r = requests.post(url, json={"chat_id": CHAT_ID, "text": text, "parse_mode": "HTML"}, timeout=10)
        r.raise_for_status()
        log.info("Wysłano ✓")
        return True
    except Exception as e:
        log.error(f"Błąd Telegram: {e}")
        return False

def format_signal(data):
    action   = data.get("action", "").upper()
    ticker   = data.get("ticker", "???").upper()
    interval = data.get("interval", "1")
    entry    = data.get("entry", "—")
    tp1      = data.get("tp1",  "—")
    tp2      = data.get("tp2",  "—")
    tp3      = data.get("tp3",  "—")
    sl       = data.get("sl",   "—")
    rr       = data.get("rr",   "3.0")
    now      = datetime.utcnow().strftime("%d.%m.%Y  %H:%M UTC")

    if action == "LONG":
        return (
            f"🟢 <b>SYGNAŁ LONG</b>\n"
            f"━━━━━━━━━━━━━━━━━━━━━━\n"
            f"📌 <b>Para:</b>  <code>#{ticker}</code>   ⏱ {interval}M\n"
            f"━━━━━━━━━━━━━━━━━━━━━━\n"
            f"💰 <b>ENTRY</b>   <code>{entry}</code>\n"
            f"\n"
            f"🎯 <b>TP1</b>     <code>{tp1}</code>\n"
            f"🎯 <b>TP2</b>     <code>{tp2}</code>\n"
            f"🏆 <b>TP3</b>     <code>{tp3}</code>\n"
            f"\n"
            f"🛑 <b>SL</b>      <code>{sl}</code>\n"
            f"━━━━━━━━━━━━━━━━━━━━━━\n"
            f"📐 <b>R:R</b>  1 : {rr}\n"
            f"━━━━━━━━━━━━━━━━━━━━━━\n"
            f"🤖 SwiftTrade Pro  •  {now}"
        )
    if action == "SHORT":
        return (
            f"🔴 <b>SYGNAŁ SHORT</b>\n"
            f"━━━━━━━━━━━━━━━━━━━━━━\n"
            f"📌 <b>Para:</b>  <code>#{ticker}</code>   ⏱ {interval}M\n"
            f"━━━━━━━━━━━━━━━━━━━━━━\n"
            f"💰 <b>ENTRY</b>   <code>{entry}</code>\n"
            f"\n"
            f"🎯 <b>TP1</b>     <code>{tp1}</code>\n"
            f"🎯 <b>TP2</b>     <code>{tp2}</code>\n"
            f"🏆 <b>TP3</b>     <code>{tp3}</code>\n"
            f"\n"
            f"🛑 <b>SL</b>      <code>{sl}</code>\n"
            f"━━━━━━━━━━━━━━━━━━━━━━\n"
            f"📐 <b>R:R</b>  1 : {rr}\n"
            f"━━━━━━━━━━━━━━━━━━━━━━\n"
            f"🤖 SwiftTrade Pro  •  {now}"
        )
    return f"📡 <b>{action}</b> | #{ticker} | {interval}M | {entry}\n🤖 {now}"

@app.route("/webhook", methods=["POST"])
def webhook():
    try:
        data = request.get_json(force=True)
        if not data:
            return jsonify({"error": "Brak danych"}), 400
        if data.get("key") != WEBHOOK_KEY:
            return jsonify({"error": "Unauthorized"}), 401
        log.info(f"Odebrano: {data}")
        ok = send_telegram(format_signal(data))
        return jsonify({"ok": ok}), 200
    except Exception as e:
        log.error(f"Błąd: {e}")
        return jsonify({"error": str(e)}), 500

@app.route("/", methods=["GET"])
def health():
    return jsonify({"status": "running", "bot": "SwiftTrade Bot"})

@app.route("/test", methods=["GET"])
def test():
    now = datetime.utcnow().strftime("%d.%m.%Y  %H:%M UTC")
    ok = send_telegram(f"🧪 <b>TEST — SwiftTrade Bot</b>\n━━━━━━━━━━━━━━━━━━━━━━\n✅ Bot działa!\n🕐 {now}")
    return jsonify({"ok": ok})

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=PORT, debug=False)
