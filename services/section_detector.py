import re

SECTION_PATTERNS = {
    'Contact Information': [
        r'\bcontact\b', r'\bpersonal info\b', r'\bcontact details\b', r'\baddress\b'
    ],
    'Professional Summary': [
        r'\b(professional )?summary\b', r'\b(career )?objective\b', r'\bprofile\b',
        r'\babout me\b', r'\bexecutive summary\b', r'\boverview\b'
    ],
    'Education': [
        r'\beducation\b', r'\bacademics?\b', r'\bacasemic background\b',
        r'\beducational background\b', r'\bqualifications?\b', r'\bdegrees?\b'
    ],
    'Technical Skills': [
        r'\b(technical |core |key )?skills\b', r'\bcompetencies\b', r'\btechnologies\b',
        r'\btech stack\b', r'\bprogramming languages\b', r'\btools & technologies\b',
        r'\bexpertise\b'
    ],
    'Work Experience': [
        r'\b(work |professional )?experience\b', r'\bemployment( history)?\b',
        r'\bwork history\b', r'\binternships?\b', r'\bexperience\b'
    ],
    'Projects': [
        r'\bprojects?\b', r'\bacademic projects\b', r'\bpersonal projects\b',
        r'\bkey projects\b', r'\bcapstone\b'
    ],
    'Certifications': [
        r'\bcertifications?\b', r'\bcertificates?\b', r'\blicenses?\b',
        r'\bcourses\b', r'\btrainings?\b'
    ],
    'Achievements': [
        r'\bachievements?\b', r'\bawards\b', r'\bhonn?ours?\b',
        r'\baccomplishments?\b', r'\bextra[- ]curricular\b'
    ]
}

def detect_sections(text):
    """
    Identifies presence of standard resume sections using flexible regex matching.
    Returns detected_sections, missing_sections, and section_content.
    """
    detected_sections = []
    missing_sections = []
    section_content = {}
    
    if not text:
        return {
            'detected_sections': [],
            'missing_sections': list(SECTION_PATTERNS.keys()),
            'section_content': {}
        }
        
    lines = text.split('\n')
    
    # Map matched line index to section name
    found_headings = []
    for idx, line in enumerate(lines):
        clean_line = line.strip()
        if not clean_line or len(clean_line) > 50:
            continue
            
        for section, patterns in SECTION_PATTERNS.items():
            for pat in patterns:
                # Look for standalone headings or lines ending with colon
                heading_regex = rf'^{pat}\s*:?$'
                if re.search(heading_regex, clean_line, re.IGNORECASE):
                    if section not in [h[1] for h in found_headings]:
                        found_headings.append((idx, section, clean_line))
                    break

    # If contact info wasn't found as an explicit heading, check if header contains contact patterns
    has_contact = any(h[1] == 'Contact Information' for h in found_headings)
    if not has_contact:
        # Check first 8 lines for email/phone
        top_text = "\n".join(lines[:8])
        if re.search(r'[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+', top_text):
            found_headings.append((0, 'Contact Information', 'Header Info'))

    found_headings.sort(key=lambda x: x[0])
    
    detected_sections = [h[1] for h in found_headings]
    missing_sections = [sec for sec in SECTION_PATTERNS.keys() if sec not in detected_sections]
    
    # Extract content between headings
    for i, (idx, sec_name, _) in enumerate(found_headings):
        start = idx + 1
        end = found_headings[i+1][0] if i + 1 < len(found_headings) else len(lines)
        section_content[sec_name] = "\n".join(lines[start:end]).strip()
        
    return {
        'detected_sections': detected_sections,
        'missing_sections': missing_sections,
        'section_content': section_content
    }
