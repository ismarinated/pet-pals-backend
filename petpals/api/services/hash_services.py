import hmac
import hashlib


def calculate_file_hash(file_obj, chunk_size=8192):
    hasher = hashlib.sha256()

    while chunk := file_obj.read(chunk_size):
        hasher.update(chunk)

    file_obj.seek(0)

    return hasher.hexdigest()


# def calculate_file_hash(file):
#     hasher = hashlib.sha256()

#     for chunk in file.chunks():
#         hasher.update(chunk)

#     file.seek(0)

#     return hasher.hexdigest()


def is_telegram_auth_valid(data: dict, bot_token: str = None) -> bool:
    if bot_token is None:
        bot_token = os.getenv("TELEGRAM_BOT_TOKEN")

    received_hash = data.pop("hash", "")

    # Сортировка и формирование строки
    data_check_string = "\n".join(f"{k}={v}" for k, v in sorted(data.items()))

    # SHA256 от bot_token → используется как ключ
    secret_key = hashlib.sha256(bot_token.encode()).digest()

    # HMAC-SHA256 от строки с ключом
    hmac_hash = hmac.new(
        secret_key, data_check_string.encode(), hashlib.sha256
    ).hexdigest()

    return hmac_hash == received_hash
