"""
Namuna mahsulotlarni qo'shish uchun skript
"""
import sys
sys.path.insert(0, '.')

from app import app, db
from models import Product, User

sample_products = [
    # Loyihalar
    {
        'title': 'Elektron do\'kon loyihasi',
        'description': 'Python va Django asosida qurilgan to\'liq funksional elektron do\'kon loyihasi. Savat, to\'lov tizimi, admin panel va boshqa imkoniyatlar mavjud.',
        'price': 500000,
        'category': 'Loyihalar'
    },
    {
        'title': 'Restoran bron qilish tizimi',
        'description': 'React va Node.js da yaratilgan restoran stollarini onlayn bron qilish loyihasi. Realtime bildirishnomalar bilan.',
        'price': 750000,
        'category': 'Loyihalar'
    },
    {
        'title': 'Kutubxona boshqaruv tizimi',
        'description': 'PHP Laravel frameworkda yozilgan kutubxona avtomatlashtirish tizimi. Kitoblarni qidirish, olib berish va qaytarish kuzatuvi.',
        'price': 400000,
        'category': 'Loyihalar'
    },
    
    # Kurs ishlari
    {
        'title': 'Ma\'lumotlar bazasi kurs ishi',
        'description': 'MySQL da universitetning talabalar ma\'lumotlar bazasini loyihalash. ER diagramma, normalizatsiya va SQL so\'rovlar to\'plami.',
        'price': 150000,
        'category': 'Kurs ishlari'
    },
    {
        'title': 'Algoritmlar va ma\'lumotlar strukturasi',
        'description': 'C++ tilida yozilgan algoritmlar bo\'yicha kurs ishi. Sorting, searching, graph algoritmlari bilan.',
        'price': 200000,
        'category': 'Kurs ishlari'
    },
    {
        'title': 'Veb dasturlash kurs ishi',
        'description': 'HTML, CSS, JavaScript va PHP da yozilgan onlayn do\'kon loyihasi. To\'liq dokumentatsiya bilan.',
        'price': 180000,
        'category': 'Kurs ishlari'
    },
    
    # Botlar
    {
        'title': 'Telegram do\'kon bot',
        'description': 'Aiogram 3.0 da yozilgan to\'liq funksional Telegram do\'kon boti. Katalog, savat, to\'lov va admin panel.',
        'price': 350000,
        'category': 'Botlar'
    },
    {
        'title': 'Discord musiqa bot',
        'description': 'Python discord.py da yozilgan musiqa boti. YouTube, Spotify va SoundCloud dan musiqa ijro etish.',
        'price': 250000,
        'category': 'Botlar'
    },
    {
        'title': 'Telegram guruh moderator bot',
        'description': 'Guruhlarni boshqarish uchun moderator bot. Spam filtr, warn tizimi, avtomatik javoblar.',
        'price': 200000,
        'category': 'Botlar'
    },
    
    # Saytlar
    {
        'title': 'Portfolio veb-sayt',
        'description': 'Zamonaviy dizaynli portfolio sayti. React va TailwindCSS da qurilgan. Dark/Light mode, animatsiyalar.',
        'price': 300000,
        'category': 'Saytlar'
    },
    {
        'title': 'Landing page shablon',
        'description': 'Marketing uchun optimallashtirilgan landing page. Bootstrap 5, AOS animatsiyalar, SEO optimizatsiya.',
        'price': 150000,
        'category': 'Saytlar'
    },
    {
        'title': 'Kompaniya korporativ sayti',
        'description': 'WordPress da yaratilgan korporativ veb-sayt. Blog, galereya, kontakt formalar va admin panel.',
        'price': 450000,
        'category': 'Saytlar'
    },
    
    # Obunalar
    {
        'title': 'Netflix Premium 1 oy',
        'description': 'Netflix Premium obunasi 1 oylik. 4K sifat, 4 ta qurilma, barcha kontentga kirish.',
        'price': 50000,
        'category': 'Obunalar'
    },
    {
        'title': 'Spotify Premium 6 oy',
        'description': 'Spotify Premium 6 oylik obuna. Reklamasiz musiqa, offline tinglash, yuqori sifat.',
        'price': 80000,
        'category': 'Obunalar'
    },
    {
        'title': 'ChatGPT Plus 1 oy',
        'description': 'OpenAI ChatGPT Plus obunasi. GPT-4 ga kirish, tezroq javoblar, prioritet kirish.',
        'price': 200000,
        'category': 'Obunalar'
    },
    
    # Raqamli xizmatlar
    {
        'title': 'Logo dizayn xizmati',
        'description': 'Professional logo dizayn. 3 ta variant, cheksiz tuzatishlar, barcha formatlar (PNG, SVG, AI).',
        'price': 250000,
        'category': 'Raqamli xizmatlar'
    },
    {
        'title': 'Veb-sayt SEO optimizatsiya',
        'description': 'Veb-saytingizni Google uchun optimizatsiya qilish. Texnik audit, meta teglar, tezlik optimizatsiya.',
        'price': 400000,
        'category': 'Raqamli xizmatlar'
    },
    {
        'title': 'Video montaj xizmati',
        'description': 'Professional video montaj. YouTube, Instagram, TikTok uchun. Effektlar, musiqa, subtitrlar.',
        'price': 150000,
        'category': 'Raqamli xizmatlar'
    },
]

with app.app_context():
    # Admin foydalanuvchini topish
    admin = User.query.filter_by(is_admin=True).first()
    
    if not admin:
        print("Admin topilmadi! Avval adminni yarating.")
    else:
        # Mavjud mahsulotlarni tekshirish
        existing = Product.query.count()
        print(f"Mavjud mahsulotlar soni: {existing}")
        
        # Yangi mahsulotlarni qo'shish
        for product_data in sample_products:
            product = Product(
                title=product_data['title'],
                description=product_data['description'],
                price=product_data['price'],
                category=product_data['category'],
                seller_id=admin.id,
                status='approved'  # Avtomatik tasdiqlangan
            )
            db.session.add(product)
        
        db.session.commit()
        print(f"{len(sample_products)} ta namuna mahsulot qo'shildi!")
        
        # Kategoriyalar bo'yicha hisoblash
        categories = ['Loyihalar', 'Kurs ishlari', 'Botlar', 'Saytlar', 'Obunalar', 'Raqamli xizmatlar']
        for cat in categories:
            count = Product.query.filter_by(category=cat, status='approved').count()
            print(f"  - {cat}: {count} ta")
