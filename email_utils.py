from flask_mail import Mail, Message
from flask import render_template_string

mail = Mail()

def send_verification_email(email, code):
    """Tasdiqlash kodini yuborish"""
    try:
        html_template = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <style>
                body {{ font-family: 'Lexend', sans-serif; background: #f5f5f5; padding: 20px; }}
                .container {{ max-width: 600px; margin: 0 auto; background: white; padding: 40px; border-radius: 10px; }}
                .logo {{ text-align: center; font-size: 32px; color: #4F46E5; margin-bottom: 30px; }}
                .code {{ font-size: 36px; font-weight: bold; text-align: center; color: #1F2937; 
                         background: #F3F4F6; padding: 20px; border-radius: 8px; letter-spacing: 8px; margin: 30px 0; }}
                .info {{ color: #6B7280; text-align: center; margin-top: 20px; }}
                .warning {{ color: #DC2626; font-size: 14px; text-align: center; margin-top: 30px; }}
            </style>
        </head>
        <body>
            <div class="container">
                <div class="logo">💎 loyihabozor.uz</div>
                <h2 style="text-align: center; color: #1F2937;">Emailni tasdiqlash</h2>
                <p style="text-align: center; color: #6B7280;">Quyidagi kodni kiriting:</p>
                <div class="code">{code}</div>
                <p class="info">Kod 10 daqiqa davomida amal qiladi</p>
                <p class="warning">Agar siz bu so'rovni yubormasangiz, ushbu emailni e'tiborsiz qoldiring.</p>
            </div>
        </body>
        </html>
        """
        
        msg = Message(
            subject='loyihabozor.uz - Tasdiqlash kodi',
            recipients=[email],
            html=html_template
        )
        
        mail.send(msg)
        return True
    except Exception as e:
        print(f"Email yuborishda xato: {e}")
        # Agar email ishlamasa, kodni konsolga chiqaramiz (test uchun)
        print(f"\n{'='*30}\nTASDIQLASH KODI: {code}\n{'='*30}\n")
        return True


def send_product_approved_email(user_email, product_title):
    """Mahsulot tasdiqlanganda xabar yuborish"""
    try:
        html_template = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <style>
                body {{ font-family: 'Lexend', sans-serif; background: #f5f5f5; padding: 20px; }}
                .container {{ max-width: 600px; margin: 0 auto; background: white; padding: 40px; border-radius: 10px; }}
                .logo {{ text-align: center; font-size: 32px; color: #4F46E5; margin-bottom: 30px; }}
                .success {{ background: #10B981; color: white; padding: 20px; border-radius: 8px; text-align: center; }}
            </style>
        </head>
        <body>
            <div class="container">
                <div class="logo">💎 loyihabozor.uz</div>
                <div class="success">
                    <h2>✅ E'loningiz tasdiqlandi!</h2>
                    <p style="margin: 15px 0;">"{product_title}"</p>
                </div>
                <p style="text-align: center; margin-top: 30px; color: #6B7280;">
                    Endi sizning e'loningiz barcha foydalanuvchilar uchun ko'rinadi.
                </p>
            </div>
        </body>
        </html>
        """
        
        msg = Message(
            subject='E\'loningiz tasdiqlandi - loyihabozor.uz',
            recipients=[user_email],
            html=html_template
        )
        
        mail.send(msg)
        return True
    except Exception as e:
        print(f"Email yuborishda xato: {e}")
        return False
