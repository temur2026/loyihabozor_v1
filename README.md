# 💎 loyihabozor.uz v2.0 - ZAMONAVIY VERSIYA

🎉 **Yangi xususiyatlar:**
- ✨ Zamonaviy gradient dizayn
- 🤖 AI Chat Bot (har qanday savolga javob)
- 🔒 Xavfsizlik tizimi (parol: temurbek)
- 💬 Floating chat tugmalari
- 🎨 Glassmorphism efektlar
- 🌊 Animatsiyalar va gradient background
- 📱 Responsive dizayn

## 🚀 TEZKOR ISHGA TUSHIRISH

### 1. Arxivni ochish
```bash
tar -xzf loyihabozor_v2.tar.gz
cd loyihabozor_v2
```

### 2. Virtual environment
```bash
python -m venv venv
source venv/bin/activate  # Linux/Mac
# yoki
venv\Scripts\activate     # Windows
```

### 3. Kutubxonalar
```bash
pip install -r requirements.txt
```

### 4. .env fayli
```bash
cp .env.example .env
```

**.env** fayliga minimal sozlamalar:
```env
SECRET_KEY=your-secret-key
DATABASE_URL=sqlite:///loyihabozor.db

# Email (Gmail)
MAIL_USERNAME=your-email@gmail.com
MAIL_PASSWORD=your-app-password

# AI (ixtiyoriy, chat bot uchun)
ANTHROPIC_API_KEY=your-claude-api-key
```

### 5. Ishga tushirish
```bash
python app.py
```

**Sayt:** http://localhost:5000

## 🔐 XAVFSIZLIK

### Saytni qulflash:
1. O'ng tarafdagi **🔒 Qulf** tugmasini bosing
2. Sayt qulflanadi
3. Ochish uchun parol: **temurbek**

## 🤖 AI CHAT BOT

### Foydalanish:
1. O'ng tarafdagi **💬 Chat** tugmasini bosing
2. Savolingizni yozing
3. AI darhol javob beradi!

**AI qila oladigan ishlar:**
- Platformadan foydalanishga yordam
- Mahsulotlar haqida ma'lumot
- Umumiy savolarga javob
- Yo'l-yo'riq ko'rsatish

## 🎨 AI YORDAMCHI MA'LUMOTI

**🤖 AI Info** tugmasini bosing va quyidagilarni ko'ring:
- Content Improver - e'lonlarni professional qilish
- Smart Search - aqlli qidiruv
- Chat Safety - xavfsizlik nazorati
- 24/7 Chat Bot - doimiy yordam

## ⚡ YANGI XUSUSIYATLAR

### 1. Zamonaviy Dizayn
- Gradient background (animatsiyali)
- Glassmorphism kartalar
- Floating particles
- Smooth animations
- Modern typography (Montserrat + Plus Jakarta Sans)

### 2. AI Chat Bot
```javascript
// Endpoint: /api/chat-bot
POST /api/chat-bot
{
  "message": "Savolingiz"
}

Response:
{
  "response": "AI javobi"
}
```

### 3. Xavfsizlik Tizimi
- Local storage orqali qulflash
- Parol himoyasi
- Lock screen modal
- Xavfsiz ochish

### 4. Floating Tugmalar
- **💬 Chat Bot** - AI bilan suhbat
- **🤖 AI Info** - AI haqida ma'lumot
- **🔒 Xavfsizlik** - Saytni qulflash

## 📱 MOBILE RESPONSIVE

Barcha qurilmalarda mukammal ishlaydi:
- 📱 Telefon (320px+)
- 💻 Planshet (768px+)
- 🖥️ Desktop (1024px+)

## 🎯 DEFAULT HISOBLAR

**Admin:**
- Email: admin@loyihabozor.uz
- Parol: admin123
- URL: /admin

**Xavfsizlik paroli:**
- temurbek

## 🛠️ TEXNOLOGIYALAR

**Backend:**
- Flask 3.0
- SQLAlchemy
- Claude AI (Anthropic)
- Flask-Login
- Flask-Mail

**Frontend:**
- Tailwind CSS
- Vanilla JavaScript
- Font Awesome Icons
- Google Fonts (Montserrat, Plus Jakarta Sans)

**Dizayn:**
- Glassmorphism
- Gradient backgrounds
- CSS animations
- Floating particles
- Modern UI/UX

## 📂 FAYL STRUKTURASI

```
loyihabozor_v2/
├── app.py              # Flask app (+ chat bot API)
├── config.py
├── models.py
├── ai_utils.py
├── email_utils.py
├── requirements.txt
├── .env.example
│
├── templates/
│   ├── base.html       # YANGI zamonaviy dizayn
│   ├── index.html      # YANGI bosh sahifa
│   ├── auth/           # Login, Register, Verify
│   ├── products/       # Catalog, Detail, Create
│   ├── chat/           # Chat, Conversations
│   ├── profile/        # Cabinet, Complete
│   └── admin/          # Dashboard
│
└── static/
    └── uploads/        # Rasmlar
```

## 🚀 FUNKSIYALAR

### ✅ Mavjud
- [x] Zamonaviy gradient dizayn
- [x] AI Chat Bot
- [x] Xavfsizlik tizimi (parol bilan)
- [x] AI Info modal
- [x] Floating tugmalar
- [x] Email verification
- [x] Product CRUD
- [x] Real-time chat
- [x] AI content improvement
- [x] Admin panel
- [x] Light/Dark animations

### 🔮 Kelajakda
- [ ] WebSocket real-time chat
- [ ] Push notifications
- [ ] Payment integration
- [ ] Rating system
- [ ] Advanced analytics

## ⚠️ MUHIM ESLATMALAR

1. **AI Chat Bot** ishlashi uchun `.env` fayliga `ANTHROPIC_API_KEY` qo'shing
2. Agar AI key bo'lmasa, oddiy javoblar qaytaradi
3. **Xavfsizlik paroli**: temurbek (o'zgartirish kerak bo'lsa, base.html da)
4. Admin parolini darhol o'zgartiring!

## 🎨 DIZAYN CUSTOMIZATION

`templates/base.html` faylida:
- Gradient ranglarni o'zgartirish (line 28-32)
- Parolni o'zgartirish (JavaScript qismida)
- Tugma pozitsiyalarini sozlash
- Animatsiya tezligini o'zgartirish

## 💡 MASLAHATLAR

1. **AI Chat Bot** uchun Claude API key oling: https://console.anthropic.com/
2. **Gmail** uchun App Password yarating
3. **Xavfsizlik** parolini murakkablashtiring
4. Production da **SECRET_KEY** ni o'zgartiring

## 🆘 YORDAM

**Savollar bo'lsa:**
1. README.md ni o'qing
2. .env sozlamalarini tekshiring
3. Console xatolarni ko'ring
4. Issue oching

## 🎉 TAYYOR!

Hoziroq ishlatishingiz mumkin:

```bash
python app.py
```

Sayt: http://localhost:5000

**Floating tugmalarni sinab ko'ring:**
- 💬 Chat Bot bilan gaplashing
- 🤖 AI haqida o'qing
- 🔒 Saytni qulflang

Muvaffaqiyatlar! 🚀
