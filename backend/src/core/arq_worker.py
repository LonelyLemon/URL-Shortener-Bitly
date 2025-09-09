from arq import cron
from arq.connections import RedisSettings
from src.auth.send_mail import send_reset_email, send_login_otp_email, send_verification_email
from src.apikeys.log_api_usage import log_api_usage


class WorkerSettings:
    functions = [
        send_reset_email,
        send_verification_email,
        send_login_otp_email,
        log_api_usage,
    ]

    redis_settings = RedisSettings(
        host="127.0.0.1",
        port=6379,
        database=0,
    )
