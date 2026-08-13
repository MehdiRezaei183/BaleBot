import time
import requests

from DataBaseHandeler import *
from AIHandeler import *
from config import *
from fileHandeler import *
conn = initDB()


def build_message(chat_id, message_id, content, is_bot):
    return {
        "chat_id": chat_id,
        "message_id": message_id,
        "content": content,
        "role": "user" if not is_bot else "assistant",
    }
def make_welcome_message(chat_id , text = "سلام 👋\nبه ربات خوش آمدید."):
    return {
        "chat_id": chat_id,
        "text": text,
        "reply_markup": {
            "keyboard": [
                [
                    {
                        "text": "🗑 پاک کردن حافظه"
                    }
                ]
            ],
            "resize_keyboard": True,
            "one_time_keyboard": False
        }
    }

def handelText(update):
    message = update["message"]

    chat_id = message["chat"]["id"]
    message_id = message["message_id"]
    text = message["text"]
    is_bot = message["from"]["is_bot"]

    insertMessage(
        conn,
        build_message(chat_id, message_id, text, is_bot)
    )

    # ---------------- Commands ---------------- #

    if text == "/start":

        payload = make_welcome_message(chat_id)
    elif text == '🗑 پاک کردن حافظه':
        deleteHistory(conn, chat_id)
        payload = make_welcome_message(chat_id, "تاریخچه پاک شد.")
    else:

        ai_response = getAIResponse(chat_id)

        payload = {
            "chat_id": chat_id,
            "text": ai_response["choices"][0]["message"]["content"]
        }

        insertMessage(
            conn,
            build_message(
                chat_id,
                message_id + len(updates),
                ai_response["choices"][0]["message"]["content"],
                True
            )
        )
    return payload
def handleDocument(update):
    chat_id = update['message']["chat"]["id"]
    message_id = update['message']["message_id"]

    fileName = update["message"]["document"]["file_name"]
    payload = {
        "file_id": update['message']['document']['file_id']
    }
    link = requests.get(
        BASE_URL + "getFile",
        json=payload
    ).json()
    DownloadURL = f"https://tapi.bale.ai/file/bot{TOKEN}/{link['result']['file_path']}"
    File = requests.get(
        DownloadURL
    )
    savePath = saveFile(chat_id , fileName , File )
    message = build_message(chat_id , update["message"]["message_id"] , str(savePath) , False)
    insertMessage(conn , message)
    ai_response = getAIResponse(chat_id)
    payload = {
        "chat_id": chat_id,
        "text": ai_response["choices"][0]["message"]["content"]
    }
    insertMessage(
        conn,
        build_message(
            chat_id,
            message_id + len(updates),
            ai_response["choices"][0]["message"]["content"],
            True
        )
    )
    return payload
# showMessages(conn)
while True:

    offset = getOffset(conn)[0]
    response = requests.get(
        BASE_URL + "getUpdates",
        params={"offset": offset}
    ).json()

    if not response["ok"]:
        continue

    updates = response["result"]

    if not updates:
        continue

    for update in updates:

        payload = None
        if 'document' in update['message']:
            payload = handleDocument(update)
        else:
            payload = handelText(update)

        # ------------------------------------------ #

        requests.post(
            BASE_URL + "sendMessage",
            json=payload
        )

        offset = update["update_id"] + 1
        updateOffset(conn, offset)

        time.sleep(3)
