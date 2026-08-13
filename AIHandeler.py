import requests
from DataBaseHandeler import getHistory , initDB
from config import *




def getAIResponse(chatID):
    API_KEY = AI_API_KEY
    BASE_URL = AI_BASE_URL

    history = getHistory(initDB(), chatID, 5)
    messages = [
        {
            "role": "system",
            "content": """
    تو یک دستیار فارسی هستی.
    برای پاسخ دادن، بیشترین تمرکز را روی آخرین پیام کاربر بگذار.
    از پیام‌های قبلی فقط برای حفظ زمینه و حافظه استفاده کن.
    اگر پیام‌های قبلی با سؤال آخر مرتبط نبودند، آن‌ها را نادیده بگیر.
    """
        }
    ]

    messages.extend(history)
    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json"
    }
    payload = {
        "model": "hamyar-pro",
        "messages": messages,
        "temperature": 0.7,
        "max_tokens": 500
    }
    response = requests.post(
        BASE_URL,
        headers=headers,
        json=payload,
        timeout=30
    )
    return response.json()
