import re
from PyPDF2 import PdfReader


def extract_text_from_pdf(uploaded_file):
    """
    Extract text from a PDF file.
    """
    text = ""

    try:
        reader = PdfReader(uploaded_file)

        for page in reader.pages:
            page_text = page.extract_text()

            if page_text:
                text += page_text + "\n"

    except Exception as e:
        text = f"Error reading PDF: {str(e)}"

    return text


def extract_text_from_txt(uploaded_file):
    """
    Extract text from a text file.
    """
    try:
        return uploaded_file.read().decode("utf-8")
    except UnicodeDecodeError:
        return uploaded_file.read().decode("latin-1")


def clean_text(text):
    """
    Basic text cleaning.
    """
    text = re.sub(r"\s+", " ", text)
    text = text.strip()

    return text


def get_resume_text(uploaded_file):
    """
    Determine file type and extract text.
    """
    file_name = uploaded_file.name.lower()

    if file_name.endswith(".pdf"):
        text = extract_text_from_pdf(uploaded_file)

    elif file_name.endswith(".txt"):
        text = extract_text_from_txt(uploaded_file)

    else:
        raise ValueError("Only PDF and TXT files are supported.")

    return clean_text(text)