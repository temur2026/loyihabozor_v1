from anthropic import Anthropic
from config import Config
import re

client = None
if Config.ANTHROPIC_API_KEY:
    client = Anthropic(api_key=Config.ANTHROPIC_API_KEY)


def improve_product_description(short_description, category):
    """AI yordamida mahsulot tavsifini yaxshilash"""
    if not client:
        return short_description
    
    try:
        prompt = f"""Siz professional marketing mutaxassisiz. Quyidagi qisqa tavsifni professional va jozibali ko'rinishga keltiring.

Kategoriya: {category}
Qisqa tavsif: {short_description}

Talab:
- O'zbek tilida yozing
- Professional va ishonchli bo'lsin
- 2-3 xususiyatni ta'kidlang
- Xaridorni jalb qilsin
- 100-150 so'zdan oshmasin

Faqat yaxshilangan tavsifni bering, boshqa hech narsa yozmaslik kerak."""

        message = client.messages.create(
            model="claude-sonnet-4-20250514",
            max_tokens=500,
            messages=[{"role": "user", "content": prompt}]
        )
        
        return message.content[0].text.strip()
    except Exception as e:
        print(f"AI xatosi: {e}")
        return short_description


def smart_product_search(query, all_products):
    """AI yordamida aqlli qidiruv"""
    if not client or not all_products:
        # Oddiy qidiruv
        results = []
        query_lower = query.lower()
        for product in all_products:
            if (query_lower in product.title.lower() or 
                query_lower in product.description.lower() or 
                query_lower in product.category.lower()):
                results.append(product)
        return results
    
    try:
        # Mahsulotlarni tayyorlash
        products_text = "\n".join([
            f"ID: {p.id}, Sarlavha: {p.title}, Kategoriya: {p.category}, Narx: {p.price}, Tavsif: {p.description[:100]}"
            for p in all_products[:50]  # Faqat 50 tani tekshirish
        ])
        
        prompt = f"""Foydalanuvchi quyidagini qidirmoqda: "{query}"

Mavjud mahsulotlar:
{products_text}

Ushbu so'rovga eng mos keladigan mahsulotlarning ID raqamlarini vergul bilan ajratib bering.
Faqat ID raqamlarni yozing, boshqa hech narsa kerak emas.

Masalan: 1,5,12,3"""

        message = client.messages.create(
            model="claude-sonnet-4-20250514",
            max_tokens=100,
            messages=[{"role": "user", "content": prompt}]
        )
        
        # ID larni ajratish
        response_text = message.content[0].text.strip()
        product_ids = [int(x.strip()) for x in response_text.split(',') if x.strip().isdigit()]
        
        # ID lar bo'yicha mahsulotlarni topish
        results = [p for p in all_products if p.id in product_ids]
        return results
        
    except Exception as e:
        print(f"AI qidiruv xatosi: {e}")
        # Oddiy qidiruv
        results = []
        query_lower = query.lower()
        for product in all_products:
            if (query_lower in product.title.lower() or 
                query_lower in product.description.lower()):
                results.append(product)
        return results


def check_message_safety(message_text):
    """Xabarni xavfsizlikka tekshirish"""
    # Oddiy regex tekshiruv
    dangerous_patterns = [
        r'\b\d{16}\b',  # Karta raqami
        r'\b\d{4}\s?\d{4}\s?\d{4}\s?\d{4}\b',  # Karta raqami bo'shliqlar bilan
        r'(https?://|www\.)',  # Linklar
        r't\.me/',  # Telegram link
        r'@\w+',  # Username
        r'\+998\d{9}',  # Tel raqam
        r'\b\d{9}\b',  # Tel raqam
    ]
    
    for pattern in dangerous_patterns:
        if re.search(pattern, message_text, re.IGNORECASE):
            return False, "⚠️ Xabarda shubhali ma'lumot aniqlandi (karta raqami, link yoki telefon). Xavfsizlik uchun platformadan tashqari ma'lumot almashish taqiqlangan."
    
    # AI bilan chuqurroq tekshirish
    if client:
        try:
            prompt = f"""Quyidagi xabarni tekshiring va shubhali elementlarni aniqlang:

Xabar: {message_text}

Quyidagilarni qidiring:
- Karta raqamlari
- Bank ma'lumotlari
- Tashqi havolalar (http, www, t.me)
- Telefon raqamlari
- Email manzillar
- Platformadan tashqariga chaqirish

Faqat "XAVFSIZ" yoki "SHUBHALI" deb javob bering."""

            message = client.messages.create(
                model="claude-sonnet-4-20250514",
                max_tokens=50,
                messages=[{"role": "user", "content": prompt}]
            )
            
            response = message.content[0].text.strip().upper()
            if "SHUBHALI" in response:
                return False, "⚠️ Xabarda shubhali ma'lumot aniqlandi. Iltimos, barcha muloqotni platformada olib boring."
        except:
            pass
    
    return True, "OK"
