from flask import Flask, render_template, request, redirect, url_for, flash, jsonify, session
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from werkzeug.utils import secure_filename
from config import Config
from models import db, User, Product, Message, Advertisement, VerificationCode
from email_utils import mail, send_verification_email, send_product_approved_email
from ai_utils import improve_product_description, smart_product_search, check_message_safety
import os
from datetime import datetime
from sqlalchemy import or_, desc
from authlib.integrations.flask_client import OAuth

app = Flask(__name__)
app.config.from_object(Config)

# Extensions
db.init_app(app)
mail.init_app(app)
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'

# OAuth setup
oauth = OAuth(app)
google = oauth.register(
    name='google',
    client_id=app.config.get('GOOGLE_CLIENT_ID'),
    client_secret=app.config.get('GOOGLE_CLIENT_SECRET'),
    server_metadata_url='https://accounts.google.com/.well-known/openid-configuration',
    client_kwargs={
        'scope': 'openid email profile'
    }
)

# Upload papkasini yaratish
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))


# Helper functions
def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in app.config['ALLOWED_EXTENSIONS']


# ROUTES

@app.route('/')
def index():
    """Bosh sahifa"""
    # Tasdiqlangan mahsulotlar
    products = Product.query.filter_by(status='approved').order_by(desc(Product.created_at)).limit(12).all()
    
    # Header reklamasi
    header_ad = Advertisement.query.filter_by(position='header', active=True).first()
    
    return render_template('index.html', products=products, header_ad=header_ad)


@app.route('/register', methods=['GET', 'POST'])
def register():
    """Ro'yxatdan o'tish"""
    if current_user.is_authenticated:
        return redirect(url_for('index'))
    
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        fio = request.form.get('fio')
        
        # Emailni tekshirish
        if User.query.filter_by(email=email).first():
            flash('Bu email allaqachon ro\'yxatdan o\'tgan', 'error')
            return redirect(url_for('register'))
        
        # Foydalanuvchi yaratish
        user = User(email=email, fio=fio)
        user.set_password(password)
        
        # Tasdiqlash kodini yaratish
        code = user.generate_verification_code()
        
        db.session.add(user)
        db.session.commit()
        
        # Email yuborish
        if send_verification_email(email, code):
            session['verify_user_id'] = user.id
            flash('Emailingizga tasdiqlash kodi yuborildi', 'success')
            return redirect(url_for('verify_email'))
        else:
            flash('Email yuborishda xatolik', 'error')
    
    return render_template('auth/register.html')


@app.route('/verify-email', methods=['GET', 'POST'])
def verify_email():
    """Emailni tasdiqlash"""
    user_id = session.get('verify_user_id')
    if not user_id:
        return redirect(url_for('register'))
    
    user = User.query.get(user_id)
    if not user:
        return redirect(url_for('register'))
    
    if request.method == 'POST':
        code = request.form.get('code')
        
        if user.verification_code == code:
            user.verified = True
            db.session.commit()
            
            login_user(user)
            session.pop('verify_user_id', None)
            
            flash('Email tasdiqlandi! Profilingizni to\'ldiring', 'success')
            return redirect(url_for('complete_profile'))
        else:
            flash('Noto\'g\'ri kod', 'error')
    
    return render_template('auth/verify.html')


@app.route('/login', methods=['GET', 'POST'])
def login():
    """Tizimga kirish"""
    if current_user.is_authenticated:
        return redirect(url_for('index'))
    
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        
        user = User.query.filter_by(email=email).first()
        
        if user and user.check_password(password):
            if not user.verified:
                session['verify_user_id'] = user.id
                code = user.generate_verification_code()
                db.session.commit()
                send_verification_email(email, code)
                flash('Iltimos, emailingizni tasdiqlang', 'info')
                return redirect(url_for('verify_email'))
            
            login_user(user)
            flash('Xush kelibsiz!', 'success')
            return redirect(url_for('index'))
        else:
            flash('Email yoki parol noto\'g\'ri', 'error')
    
    return render_template('auth/login.html')


@app.route('/logout')
@login_required
def logout():
    """Tizimdan chiqish"""
    logout_user()
    flash('Tizimdan chiqdingiz', 'info')
    return redirect(url_for('index'))


# GOOGLE OAUTH ROUTES
@app.route('/auth/google')
def google_login():
    """Google OAuth orqali kirish"""
    if not app.config.get('GOOGLE_CLIENT_ID') or not app.config.get('GOOGLE_CLIENT_SECRET'):
        flash('Google OAuth sozlanmagan. Admin bilan bog\'laning.', 'error')
        return redirect(url_for('login'))
    
    redirect_uri = url_for('google_callback', _external=True)
    return google.authorize_redirect(redirect_uri)


@app.route('/auth/google/callback')
def google_callback():
    """Google OAuth callback"""
    try:
        token = google.authorize_access_token()
        user_info = token.get('userinfo')
        
        if not user_info:
            flash('Google dan ma\'lumot olib bo\'lmadi', 'error')
            return redirect(url_for('login'))
        
        email = user_info.get('email')
        name = user_info.get('name', '')
        google_id = user_info.get('sub')
        
        # Foydalanuvchini topish yoki yaratish
        user = User.query.filter_by(email=email).first()
        
        if not user:
            # Yangi foydalanuvchi yaratish
            user = User(
                email=email,
                fio=name,
                google_id=google_id,
                verified=True  # Google orqali kirganda avtomatik tasdiqlangan
            )
            db.session.add(user)
            db.session.commit()
            flash('Google orqali ro\'yxatdan o\'tdingiz!', 'success')
        else:
            # Mavjud foydalanuvchini Google ID bilan bog'lash
            if not user.google_id:
                user.google_id = google_id
                db.session.commit()
        
        login_user(user)
        flash('Xush kelibsiz!', 'success')
        
        # Agar profil to'ldirilmagan bo'lsa
        if not user.soha or not user.tel:
            return redirect(url_for('complete_profile'))
        
        return redirect(url_for('index'))
        
    except Exception as e:
        flash(f'Google bilan kirishda xatolik: {str(e)}', 'error')
        return redirect(url_for('login'))


@app.route('/complete-profile', methods=['GET', 'POST'])
@login_required
def complete_profile():
    """Profilni to'ldirish"""
    if request.method == 'POST':
        current_user.soha = request.form.get('soha')
        current_user.staj = request.form.get('staj')
        current_user.tel = request.form.get('tel')
        
        db.session.commit()
        flash('Profil to\'ldirildi!', 'success')
        return redirect(url_for('cabinet'))
    
    return render_template('profile/complete.html')


@app.route('/cabinet')
@login_required
def cabinet():
    """Shaxsiy kabinet"""
    my_products = Product.query.filter_by(seller_id=current_user.id).order_by(desc(Product.created_at)).all()
    
    # O'qilmagan xabarlar soni
    unread_messages = Message.query.filter_by(receiver_id=current_user.id, read=False).count()
    
    return render_template('profile/cabinet.html', 
                         products=my_products, 
                         unread_count=unread_messages)


@app.route('/products')
def products():
    """Barcha mahsulotlar katalogi"""
    category = request.args.get('category')
    search = request.args.get('search')
    page = request.args.get('page', 1, type=int)
    
    query = Product.query.filter_by(status='approved')
    
    if category:
        query = query.filter_by(category=category)
    
    if search:
        # AI yordamida aqlli qidiruv
        all_products = query.all()
        products_list = smart_product_search(search, all_products)
        
        # Pagination qilish
        start = (page - 1) * app.config['PRODUCTS_PER_PAGE']
        end = start + app.config['PRODUCTS_PER_PAGE']
        products_list = products_list[start:end]
        
        total = len(all_products)
    else:
        products_list = query.order_by(desc(Product.created_at)).paginate(
            page=page, per_page=app.config['PRODUCTS_PER_PAGE'], error_out=False
        )
        total = query.count()
    
    # Reklama
    sidebar_ad = Advertisement.query.filter_by(position='sidebar', active=True).first()
    
    categories = ['Loyihalar', 'Kurs ishlari', 'Botlar', 'Saytlar', 'Obunalar', 'Raqamli xizmatlar']
    
    return render_template('products/catalog.html', 
                         products=products_list,
                         categories=categories,
                         sidebar_ad=sidebar_ad,
                         current_category=category,
                         search_query=search)


@app.route('/product/<int:id>')
def product_detail(id):
    """Mahsulot tafsilotlari"""
    product = Product.query.get_or_404(id)
    
    # Ko'rishlar sonini oshirish
    product.views += 1
    db.session.commit()
    
    # O'xshash mahsulotlar
    similar = Product.query.filter_by(
        category=product.category,
        status='approved'
    ).filter(Product.id != id).limit(4).all()
    
    return render_template('products/detail.html', product=product, similar=similar)


@app.route('/product/create', methods=['GET', 'POST'])
@login_required
def create_product():
    """Yangi mahsulot yaratish"""
    if request.method == 'POST':
        title = request.form.get('title')
        description = request.form.get('description')
        price = request.form.get('price')
        category = request.form.get('category')
        use_ai = request.form.get('use_ai') == 'on'
        
        # AI yordamida tavsifni yaxshilash
        if use_ai and description:
            description = improve_product_description(description, category)
        
        # Rasmni yuklash
        image_filename = None
        if 'image' in request.files:
            file = request.files['image']
            if file and allowed_file(file.filename):
                filename = secure_filename(file.filename)
                unique_filename = f"{datetime.now().strftime('%Y%m%d%H%M%S')}_{filename}"
                filepath = os.path.join(app.config['UPLOAD_FOLDER'], unique_filename)
                file.save(filepath)
                image_filename = unique_filename
        
        product = Product(
            title=title,
            description=description,
            price=int(price),
            category=category,
            image=image_filename,
            seller_id=current_user.id,
            status='pending'
        )
        
        db.session.add(product)
        db.session.commit()
        
        flash('E\'lon yaratildi va moderatsiyaga yuborildi', 'success')
        return redirect(url_for('cabinet'))
    
    categories = ['Loyihalar', 'Kurs ishlari', 'Botlar', 'Saytlar', 'Obunalar', 'Raqamli xizmatlar']
    return render_template('products/create.html', categories=categories)


@app.route('/messages')
@login_required
def messages():
    """Barcha suhbatlar"""
    # Foydalanuvchi bilan suhbatlar
    sent = db.session.query(Message.receiver_id).filter_by(sender_id=current_user.id).distinct()
    received = db.session.query(Message.sender_id).filter_by(receiver_id=current_user.id).distinct()
    
    # Noyob foydalanuvchilar
    user_ids = set([m[0] for m in sent] + [m[0] for m in received])
    
    conversations = []
    for user_id in user_ids:
        user = User.query.get(user_id)
        last_message = Message.query.filter(
            or_(
                (Message.sender_id == current_user.id) & (Message.receiver_id == user_id),
                (Message.sender_id == user_id) & (Message.receiver_id == current_user.id)
            )
        ).order_by(desc(Message.created_at)).first()
        
        unread = Message.query.filter_by(
            sender_id=user_id,
            receiver_id=current_user.id,
            read=False
        ).count()
        
        conversations.append({
            'user': user,
            'last_message': last_message,
            'unread': unread
        })
    
    # Oxirgi xabar vaqti bo'yicha saralash
    conversations.sort(key=lambda x: x['last_message'].created_at if x['last_message'] else datetime.min, reverse=True)
    
    return render_template('chat/conversations.html', conversations=conversations)


@app.route('/chat/<int:user_id>')
@login_required
def chat(user_id):
    """Foydalanuvchi bilan chat"""
    other_user = User.query.get_or_404(user_id)
    
    # Barcha xabarlar
    chat_messages = Message.query.filter(
        or_(
            (Message.sender_id == current_user.id) & (Message.receiver_id == user_id),
            (Message.sender_id == user_id) & (Message.receiver_id == current_user.id)
        )
    ).order_by(Message.created_at).all()
    
    # O'qilmagan xabarlarni belgilash
    Message.query.filter_by(
        sender_id=user_id,
        receiver_id=current_user.id,
        read=False
    ).update({'read': True})
    db.session.commit()
    
    return render_template('chat/chat.html', other_user=other_user, messages=chat_messages)


@app.route('/send-message', methods=['POST'])
@login_required
def send_message():
    """Xabar yuborish"""
    data = request.get_json()
    receiver_id = data.get('receiver_id')
    content = data.get('content')
    product_id = data.get('product_id')
    
    # Xavfsizlikni tekshirish
    is_safe, warning = check_message_safety(content)
    
    message = Message(
        sender_id=current_user.id,
        receiver_id=receiver_id,
        content=content,
        product_id=product_id,
        is_flagged=not is_safe
    )
    
    db.session.add(message)
    db.session.commit()
    
    if not is_safe:
        return jsonify({'success': True, 'warning': warning})
    
    return jsonify({'success': True})


# ADMIN ROUTES

@app.route('/admin')
@login_required
def admin_dashboard():
    """Admin paneli"""
    if not current_user.is_admin:
        flash('Ruxsat yo\'q', 'error')
        return redirect(url_for('index'))
    
    pending_products = Product.query.filter_by(status='pending').all()
    total_users = User.query.count()
    total_products = Product.query.count()
    total_messages = Message.query.count()
    
    return render_template('admin/dashboard.html',
                         pending_products=pending_products,
                         total_users=total_users,
                         total_products=total_products,
                         total_messages=total_messages)


@app.route('/admin/approve/<int:id>')
@login_required
def approve_product(id):
    """Mahsulotni tasdiqlash"""
    if not current_user.is_admin:
        return redirect(url_for('index'))
    
    product = Product.query.get_or_404(id)
    product.status = 'approved'
    db.session.commit()
    
    # Email yuborish
    send_product_approved_email(product.seller.email, product.title)
    
    flash('E\'lon tasdiqlandi', 'success')
    return redirect(url_for('admin_dashboard'))


@app.route('/admin/reject/<int:id>')
@login_required
def reject_product(id):
    """Mahsulotni rad etish"""
    if not current_user.is_admin:
        return redirect(url_for('index'))
    
    product = Product.query.get_or_404(id)
    product.status = 'rejected'
    db.session.commit()
    
    flash('E\'lon rad etildi', 'success')
    return redirect(url_for('admin_dashboard'))


# API endpoints for AJAX

@app.route('/api/improve-description', methods=['POST'])
@login_required
def api_improve_description():
    """AI yordamida tavsifni yaxshilash"""
    data = request.get_json()
    description = data.get('description')
    category = data.get('category')
    
    improved = improve_product_description(description, category)
    return jsonify({'improved': improved})


@app.route('/api/chat-bot', methods=['POST'])
def api_chat_bot():
    """Chat bot API - har qanday savolga javob beradi"""
    from anthropic import Anthropic
    
    data = request.get_json()
    user_message = data.get('message', '')
    
    if not user_message:
        return jsonify({'response': 'Iltimos, savol yozing'})
    
    # Agar AI API mavjud bo'lmasa
    if not app.config.get('ANTHROPIC_API_KEY'):
        responses = {
            'salom': 'Salom! Sizga qanday yordam bera olaman?',
            'narx': 'Narxlar mahsulot sahifasida ko\'rsatilgan. Katalogga o\'ting.',
            'qanday': 'Men sizga loyihabozor.uz platformasi haqida ma\'lumot bera olaman. Savol bering!',
            'yordam': 'Men sizga e\'lonlar, xaridlar va platformadan foydalanish bo\'yicha yordam bera olaman.',
            'default': 'Savolingizni tushunmadim. Iltimos, boshqacha so\'rang yoki admin bilan bog\'laning.'
        }
        
        user_message_lower = user_message.lower()
        for key in responses:
            if key in user_message_lower:
                return jsonify({'response': responses[key]})
        
        return jsonify({'response': responses['default']})
    
    # Claude AI bilan javob berish
    try:
        client = Anthropic(api_key=app.config['ANTHROPIC_API_KEY'])
        
        message = client.messages.create(
            model="claude-sonnet-4-20250514",
            max_tokens=300,
            messages=[{
                "role": "user",
                "content": f"""Siz loyihabozor.uz platformasining yordamchi chat botiisiz. 
O'zbek tilida yordam bering.

Platforma haqida:
- Raqamli mahsulotlar va xizmatlar bozori
- Kategoriyalar: Loyihalar, Kurs ishlari, Botlar, Saytlar, Obunalar, Raqamli xizmatlar
- AI yordamida content yaxshilash va aqlli qidiruv
- Xavfsiz ichki chat tizimi

Foydalanuvchi savoli: {user_message}

Qisqa va foydali javob bering (2-3 jumla)."""
            }]
        )
        
        return jsonify({'response': message.content[0].text})
    except Exception as e:
        return jsonify({'response': f'Xatolik: {str(e)}'})


if __name__ == '__main__':
    with app.app_context():
        db.create_all()
        
        # Admin yaratish
        admin = User.query.filter_by(email=app.config['ADMIN_EMAIL']).first()
        if not admin:
            admin = User(
                email=app.config['ADMIN_EMAIL'],
                fio='Administrator',
                verified=True,
                is_admin=True
            )
            admin.set_password(app.config['ADMIN_PASSWORD'])
            db.session.add(admin)
            db.session.commit()
            print(f"Admin yaratildi: {app.config['ADMIN_EMAIL']}")
        else:
            # Parolni yangilash
            admin.set_password(app.config['ADMIN_PASSWORD'])
            db.session.commit()
            print(f"Admin paroli yangilandi: {app.config['ADMIN_EMAIL']}")
    
    app.run(debug=True, host='0.0.0.0', port=5000)
