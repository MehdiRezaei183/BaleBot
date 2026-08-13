import requests
import psycopg
from config import *
from fileHandeler import encode_image

def initDB():
    conn = psycopg.connect(
        host= DB['host'],
        port=DB['port'],
        dbname=DB['dbname'],
        user=DB['user'],
        password=DB['password'],
    )
    return conn
def getOffset(conn):
    cur = conn.cursor()
    cur.execute("SELECT * from params;")
    result = cur.fetchone()
    cur.close()
    return result
def updateOffset(conn, offset):
    cur = conn.cursor()
    cur.execute(f"UPDATE params set update_offset={offset}")
    conn.commit()
    cur.close()
def insertMessage(conn , message):
    cur = conn.cursor()
    cur.execute("""INSERT INTO messages(chat_id , content , role , message_id) 
                VALUES (%s,%s,%s,%s);""",(message['chat_id'], message['content'], message['role'], message['message_id']))
    conn.commit()
    cur.close()
def showMessages(conn):
    cur = conn.cursor()
    cur.execute("SELECT * FROM messages")
    messages = cur.fetchall()
    for message in messages:
        print(message)
    cur.close()
def getHistory(conn, chat_id, numbers_messages=10):
    cur = conn.cursor()

    cur.execute("""SELECT role, content
                    FROM (
                        SELECT role, content , created_at
                        FROM messages
                        WHERE chat_id = %s
                        ORDER BY created_at DESC
                        LIMIT %s
                    ) AS history
                    ORDER BY created_at ASC;""", (chat_id, numbers_messages))

    rows = cur.fetchall()
    history = []
    total_rows = len(rows)

    for i, (role, content) in enumerate(rows):


        if content.startswith('file'):
            history.append({
                'role': role,
                'content': [
                    {
                        'type': 'image_url',
                        "image_url": {
                            'url': f"data:image/jpeg;base64,{encode_image(content)}"
                        }
                    }
                ]
            })
        else:
            history.append({
                'role': role,
                'content': content
            })

    return history
def deleteHistory(conn, chat_id):
    cur = conn.cursor()
    cur.execute("DELETE FROM messages WHERE chat_id = %s;", (chat_id,))
    conn.commit()
    cur.close()
