import os
import re

def parse_resume(file_path):
    """
    Extracts text and contact details from PDF or DOCX files.
    Detects scanned/image-only PDFs and flags OCR requirement.
    """
    ext = os.path.splitext(file_path)[1].lower()
    raw_text = ""
    page_count = 0
    is_scanned = False
    
    if ext == '.pdf':
        raw_text, page_count, is_scanned = _parse_pdf(file_path)
    elif ext == '.docx':
        raw_text, page_count = _parse_docx(file_path)
    else:
        raise ValueError(f"Unsupported file format: {ext}")
        
    # Clean text
    clean_text = _clean_text(raw_text)
    
    # Extract contact info
    contact_info = _extract_contact_info(clean_text)
    
    return {
        'raw_text': clean_text,
        'page_count': page_count,
        'is_scanned': is_scanned,
        'contact_info': contact_info,
        'file_type': ext.replace('.', '').upper()
    }

def _parse_pdf(file_path):
    text_content = []
    page_count = 0
    
    # Primary: PyMuPDF (pymupdf)
    try:
        try:
            import pymupdf as fitz
        except ImportError:
            import fitz
        doc = fitz.open(file_path)
        page_count = len(doc)
        for page in doc:
            t = page.get_text()
            if t:
                text_content.append(t)
        doc.close()
    except Exception:
        # Fallback: pdfplumber
        try:
            import pdfplumber
            with pdfplumber.open(file_path) as pdf:
                page_count = len(pdf.pages)
                for page in pdf.pages:
                    t = page.extract_text()
                    if t:
                        text_content.append(t)
        except Exception as e:
            raise RuntimeError(f"Failed to read PDF document: {str(e)}")
            
    full_text = "\n".join(text_content).strip()
    
    # Scanned detection heuristic: if text is very short (< 50 chars) but has pages
    is_scanned = (len(full_text.strip()) < 50 and page_count > 0)
    
    return full_text, page_count, is_scanned

def _parse_docx(file_path):
    try:
        import docx
        doc = docx.Document(file_path)
        paragraphs = [p.text for p in doc.paragraphs if p.text.strip()]
        for table in doc.tables:
            for row in table.rows:
                row_text = [cell.text.strip() for cell in row.cells if cell.text.strip()]
                if row_text:
                    paragraphs.append(" | ".join(row_text))
        full_text = "\n".join(paragraphs).strip()
        # Rough page estimation for docx (approx 400 words per page)
        words = len(full_text.split())
        est_pages = max(1, round(words / 400))
        return full_text, est_pages
    except Exception as e:
        raise RuntimeError(f"Failed to read DOCX document: {str(e)}")

def _clean_text(text):
    if not text:
        return ""
    # Normalize unicode and whitespace
    text = re.sub(r'\r\n|\r', '\n', text)
    text = re.sub(r'[\t ]+', ' ', text)
    # Remove excessive blank lines
    text = re.sub(r'\n{3,}', '\n\n', text)
    return text.strip()

def _extract_contact_info(text):
    contact = {
        'name': None,
        'email': None,
        'phone': None,
        'linkedin': None,
        'github': None
    }
    
    if not text:
        return contact
        
    lines = [line.strip() for line in text.split('\n') if line.strip()]
    
    # Email extraction
    email_pattern = r'[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+'
    email_match = re.search(email_pattern, text)
    if email_match:
        contact['email'] = email_match.group(0).strip('.,;')
        
    # Phone number extraction (handles international and standard formats)
    phone_pattern = r'(?:(?:\+|00)\d{1,3}[\s-]?)?(?:\(?\d{2,5}\)?[\s-]?)?\d{3,5}[\s-]?\d{4,5}'
    # Filter matches to valid length candidates
    for match in re.finditer(phone_pattern, text):
        digits = re.sub(r'\D', '', match.group(0))
        if 10 <= len(digits) <= 15:
            contact['phone'] = match.group(0).strip()
            break
            
    # LinkedIn
    linkedin_pattern = r'(?:https?:\/\/)?(?:www\.)?linkedin\.com\/(?:in|pub)\/[a-zA-Z0-9_-]+'
    linkedin_match = re.search(linkedin_pattern, text, re.IGNORECASE)
    if linkedin_match:
        contact['linkedin'] = linkedin_match.group(0)
        
    # GitHub
    github_pattern = r'(?:https?:\/\/)?(?:www\.)?github\.com\/[a-zA-Z0-9_-]+'
    github_match = re.search(github_pattern, text, re.IGNORECASE)
    if github_match:
        contact['github'] = github_match.group(0)
        
    # Name extraction heuristic: First prominent non-email/non-phone line in first 5 lines
    for line in lines[:5]:
        # Skip if contains email or phone or url
        if re.search(email_pattern, line) or (contact['phone'] and contact['phone'] in line):
            continue
        if 'linkedin.com' in line.lower() or 'github.com' in line.lower():
            continue
        if re.match(r'^(curriculum vitae|resume|cv|biodata)', line, re.IGNORECASE):
            continue
        # Words check: typically 2 to 4 words, letters only
        words = line.split()
        if 1 <= len(words) <= 4 and all(re.match(r'^[A-Za-z.\'-]+$', w) for w in words):
            if len(line) <= 40:
                contact['name'] = line.strip()
                break
                
    return contact
