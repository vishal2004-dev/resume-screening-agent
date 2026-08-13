import os
import logging
from typing import Optional

logger = logging.getLogger(__name__)

def parse_pdf(filepath: str) -> Optional[str]:
    """
    Parses a PDF file and extracts text.
    First tries pdfplumber, falls back to PyPDF2.
    """
    try:
        import pdfplumber
        try:
            with pdfplumber.open(filepath) as pdf:
                text = "\n".join(page.extract_text() or "" for page in pdf.pages)
            if text.strip():
                logger.info(f"Successfully parsed PDF {filepath} using pdfplumber.")
                return text
        except Exception as e:
            logger.warning(f"pdfplumber failed for {filepath}: {e}. Falling back to PyPDF2.")
            
        import PyPDF2
        with open(filepath, 'rb') as f:
            reader = PyPDF2.PdfReader(f)
            text = "\n".join(page.extract_text() or "" for page in reader.pages)
            if text.strip():
                logger.info(f"Successfully parsed PDF {filepath} using PyPDF2.")
                return text
        
        logger.error(f"Both pdfplumber and PyPDF2 failed to extract text from {filepath} or file is empty.")
        return None
    except Exception as e:
        logger.error(f"Failed to parse PDF {filepath}: {e}")
        return None

def parse_docx(filepath: str) -> Optional[str]:
    """
    Parses a DOCX file and extracts text using python-docx.
    """
    try:
        import docx
        doc = docx.Document(filepath)
        text = "\n".join(para.text for para in doc.paragraphs)
        logger.info(f"Successfully parsed DOCX {filepath}.")
        return text
    except Exception as e:
        logger.error(f"Failed to parse DOCX {filepath}: {e}")
        return None

def parse_txt(filepath: str) -> Optional[str]:
    """
    Parses a TXT file and extracts text.
    Tries UTF-8, then falls back to latin-1.
    """
    try:
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                text = f.read()
            logger.info(f"Successfully parsed TXT {filepath} using utf-8.")
            return text
        except UnicodeDecodeError:
            logger.warning(f"UTF-8 decoding failed for {filepath}. Falling back to latin-1.")
            with open(filepath, 'r', encoding='latin-1') as f:
                text = f.read()
            logger.info(f"Successfully parsed TXT {filepath} using latin-1.")
            return text
    except Exception as e:
        logger.error(f"Failed to parse TXT {filepath}: {e}")
        return None

def parse_resume(filepath: str) -> dict:
    """
    Detects format from extension (.pdf, .docx, .txt) and routes to appropriate parser.
    Returns a dictionary with parsing results and metadata.
    """
    filename = os.path.basename(filepath)
    result = {
        'filename': filename,
        'filepath': filepath,
        'text': None,
        'format': 'unknown',
        'status': 'error',
        'error_message': '',
        'char_count': 0
    }

    if not os.path.exists(filepath):
        result['error_message'] = f"File not found: {filepath}"
        logger.error(result['error_message'])
        return result
    
    if os.path.getsize(filepath) == 0:
        result['error_message'] = f"File is empty: {filepath}"
        logger.error(result['error_message'])
        return result

    ext = os.path.splitext(filepath)[1].lower()
    
    text = None
    if ext == '.pdf':
        result['format'] = 'pdf'
        text = parse_pdf(filepath)
    elif ext == '.docx':
        result['format'] = 'docx'
        text = parse_docx(filepath)
    elif ext == '.txt':
        result['format'] = 'txt'
        text = parse_txt(filepath)
    else:
        result['error_message'] = f"Unsupported file format: {ext}"
        logger.error(result['error_message'])
        return result

    if text is not None:
        result['text'] = text
        result['status'] = 'success'
        result['char_count'] = len(text)
        logger.info(f"Successfully processed {filepath} with {result['char_count']} characters.")
    else:
        result['error_message'] = f"Failed to extract text from {filepath}"
        logger.error(result['error_message'])

    return result
