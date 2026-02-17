from PyPDF2 import PdfReader

def extract_text_from_pdf(file_obj) -> str:
    """
    Extracts all text from a PDF file-like object.
    """
    reader = PdfReader(file_obj)
    text = ""

    for page in reader.pages:
        page_text = page.extract_text()
        if page_text:
            text += page_text + "\n"

    return text
