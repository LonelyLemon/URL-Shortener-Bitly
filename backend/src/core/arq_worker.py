from arq import cron
from arq.connections import RedisSettings

from src.auth.send_mail import send_reset_email, send_login_otp_email, send_verification_email
from src.core.config import settings
from src.usage.log_usage import log_usage


class WorkerSettings:
    functions = [
        send_reset_email,
        send_verification_email,
        send_login_otp_email,
        log_usage,
    ]

    redis_settings = RedisSettings(
        host = settings.REDIS_HOST,
        port = settings.REDIS_PORT,
        database=0,
    )
