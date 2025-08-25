import pyotp
import qrcode
import base64
import io

def generate_2fa_secret():
    key = pyotp.random_base32()
    return key
    
def generate_qr_code(email, secret_key):
    totp = pyotp.TOTP(secret_key)
    provisioning_uri = totp.provisioning_uri(name=email, issuer_name="Chatbot-AI")
    qr = qrcode.make(provisioning_uri)
    qr_byte_array = io.BytesIO()
    qr.save(qr_byte_array, format='PNG')
    qr_byte_array.seek(0)
    return base64.b64encode(qr_byte_array.getvalue()).decode('utf-8')

def verify_totp(secret_key, otp_code):
    totp = pyotp.TOTP(secret_key)
    return totp.verify(otp_code)