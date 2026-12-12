# Apna AI Telegram Bot Banao FREE 🤖
### Hindi mein sawaal, Hindi mein jawab — CODE SPI

Ye ready code hai. Tumhe coding likhni nahi hai, bas 4 step follow karo.
**Ek niyam yaad rakho: BOT_TOKEN aur GEMINI_API_KEY kisi ko mat do,
code ke andar mat likho, GitHub par mat dalo.** Ye dono chaabi hain —
jiske paas chaabi, bot uska!

---

## Step 1 — BotFather se bot banao
1. Telegram mein **@BotFather** kholo (asli wale ke naam ke saath blue tick hota hai).
2. `/newbot` bhejo.
3. Bot ka naam rakho, phir ek username rakho jo **bot** par khatam ho
   (jaise `mera_ai_dost_bot`).
4. BotFather ek **token** dega. Usey chhupa kar rakho, screenshot mein bhi mat dikhao.

## Step 2 — Free AI key banao (Gemini)
1. **Google AI Studio** (aistudio.google.com) kholo, Google account se login karo.
2. **API Keys** mein jaakar **Create API key** dabao.
3. Key copy karke chhupa kar rakho. Ye bhi password jaisi hai.
4. Sach baat: free key ki **roz ki limit** hoti hai. Limit khatam ho jaye
   toh bot us din jawab nahi dega — ye normal hai.

## Step 3 — Code GitHub par dalo
1. GitHub par ek nayi **repository** banao.
2. Is folder ki files upload karo: `bot.py`, `requirements.txt`, `render.yaml`, `README.md`.
3. Upload se pehle check kar lo — kisi file mein token ya key toh nahi likhi?
   Code mein token/key ki jagah sirf naam likhe hain (`BOT_TOKEN`, `GEMINI_API_KEY`),
   asli values hum agle step mein chhupa kar dalenge.

## Step 4 — Render par free hosting
1. **Render** (render.com) par account banao, **New → Web Service** chuno.
2. Apni GitHub repository jodo.
3. Settings:
   - **Build Command:** `pip install -r requirements.txt`
   - **Start Command:** `python bot.py`
   - **Instance Type:** Free
4. **Environment** wale hisse mein do secret dalo:
   - `BOT_TOKEN` = BotFather wala token
   - `GEMINI_API_KEY` = AI Studio wali key
5. **Deploy** dabao. 2 minute mein bot online ho jayega.
   Bot khud apna webhook set kar leta hai — tumhe kuch aur nahi karna.
6. Telegram mein apne bot ko `/start` bhejo, phir Hindi mein kuch poochho.
   Jawab aaya matlab sab sahi hai! 🎉

### Free hosting ka sach
Render ki free service **15 minute khaali rehne par so jati hai**.
Phir pehla message aane par bot ko jagane mein **ek minute tak** lag sakta hai.
Seekhne aur chhote kaam ke liye bilkul sahi hai.

---

## Apne computer par test karna hai toh
```bash
pip install -r requirements.txt
BOT_TOKEN=apna-token GEMINI_API_KEY=apni-key python bot.py
```
(WEBHOOK_URL na ho toh bot polling mode mein chal jata hai.)

## Aam galtiyan
- **Bot jawab nahi de raha:** Render par service "Live" hai? Environment mein
  dono naam sahi likhe hain — `BOT_TOKEN` aur `GEMINI_API_KEY`?
- **"Maaf karo" wala jawab aa raha hai:** Aaj ki free AI limit khatam ho sakti hai,
  ya key galat dali hai.
- **Token kisi ko de diya:** BotFather mein `/token` bhejkar naya token banao,
  purana apne aap band ho jayega, phir Render mein naya token dalo.

---
*CODE SPI — code karte raho!*
