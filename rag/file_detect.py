import magic 
def detect_file_type(data: bytes) -> str:
    mime_type = magic.from_buffer(data,mime=True,)

    return mime_type
