import os
from fastapi import UploadFile

UPLOAD_DIR = "backend/data/uploads"

def save_upload_file(file: UploadFile) -> str:
    """
    Saves uploaded file to disk and returns file path.
    """
    os.makedirs(UPLOAD_DIR, exist_ok=True)

    file_path = os.path.join(UPLOAD_DIR, file.filename)

    with open(file_path, "wb") as buffer:
        buffer.write(file.file.read())

    return file_path
