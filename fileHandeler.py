from pathlib import Path
import base64

def saveFile(chat_id , file_name,File ):
    saveDir = Path('files') / str(chat_id)
    saveDir.mkdir(parents=True, exist_ok=True)
    savePath  = saveDir / file_name

    with open(savePath, 'wb') as f:
        f.write(File.content)
    return savePath

def encode_image(image_path):
    with open(image_path, "rb") as image_file:
        return base64.b64encode(image_file.read()).decode('utf-8')
