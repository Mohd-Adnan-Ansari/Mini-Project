import re

ACTION_VERBS = [
    'developed', 'implemented', 'designed', 'built', 'created', 'managed',
    'led', 'engineered', 'architected', 'spearheaded', 'orchestrated',
    'analyzed', 'optimized', 'improved', 'reduced', 'increased', 'generated',
    'deployed', 'configured', 'tested', 'integrated', 'delivered', 'facilitated',
    'collaborated', 'researched', 'solved', 'executed', 'maintained'
]

def calculate_ats_score(resume_text, contact_info, detected_sections, missing_sections, 
                        extracted_skills, skill_categories, job_match=None):
    """
    Genuine rule-based ATS scoring engine (Total: 100 points).
    
    Categories:
    1. Formatting: 20 points
    2. Keyword Matching: 25 points
    3. Skills Matching: 25 points
    4. Section Completeness: 15 points
    5. Contact Information: 5 points
    6. Readability: 10 points
    """
    breakdown = {}
    formatting_issues = []
    
    # ----------------------------------------------------
    # 1. FORMATTING SCORE (Max 20 pts)
    # ----------------------------------------------------
    f_score = 0
    f_details = []
    
    # Standard headings detected (up to 5 pts)
    if len(detected_sections) >= 4:
        f_score += 5
        f_details.append("Detected multiple standard ATS section headings (+5)")
    elif len(detected_sections) >= 2:
        f_score += 3
        f_details.append("Detected limited standard section headings (+3)")
    else:
        formatting_issues.append("Very few standard section headings found. ATS parsers struggle to classify content.")
        
    # Word count check (300 - 1500 words is standard resume size) (up to 5 pts)
    words = resume_text.split()
    word_count = len(words)
    if 300 <= word_count <= 1500:
        f_score += 5
        f_details.append(f"Ideal resume length ({word_count} words) (+5)")
    elif 150 <= word_count < 300:
        f_score += 3
        f_details.append(f"Resume is on the shorter side ({word_count} words) (+3)")
        formatting_issues.append("Resume content is under 300 words. Consider elaborating on projects and experiences.")
    elif 1500 < word_count <= 2500:
        f_score += 3
        f_details.append(f"Resume is slightly lengthy ({word_count} words) (+3)")
        formatting_issues.append("Resume exceeds 1500 words. Try to keep it concise and targeted to 1-2 pages.")
    else:
        f_score += 1
        if word_count < 150:
            formatting_issues.append(f"Resume is critically short ({word_count} words). ATS may reject incomplete profiles.")
        else:
            formatting_issues.append(f"Resume is excessively long ({word_count} words). High risk of parsing truncation.")
            
    # Bullet points / list structure detection (up to 4 pts)
    bullet_matches = len(re.findall(r'(?:^|\n)\s*[•\-\*\u2022\u2023\u25E6\u2043\u2219]\s+', resume_text))
    if bullet_matches >= 6:
        f_score += 4
        f_details.append("Clean bullet-point formatting detected (+4)")
    elif bullet_matches >= 2:
        f_score += 2
        f_details.append("Some bullet points detected (+2)")
        formatting_issues.append("Use more bullet points instead of dense paragraphs for work and project descriptions.")
    else:
        formatting_issues.append("Minimal or no bullet points detected. ATS scanners and recruiters prefer concise bullet points.")

    # Special characters / encoding check (up to 3 pts)
    weird_chars = len(re.findall(r'[^\x00-\x7F\u2022\u2013\u2014\u2018\u2019\u201C\u201D]', resume_text))
    if weird_chars <= 10:
        f_score += 3
        f_details.append("Clean text encoding without non-standard characters (+3)")
    else:
        f_score += 1
        formatting_issues.append("Contains non-standard symbols or unusual glyphs that may corrupt ATS parsing.")

    # Page/Layout consistency (up to 3 pts)
    lines = [l.strip() for l in resume_text.split('\n') if l.strip()]
    if len(lines) >= 15:
        f_score += 3
        f_details.append("Good line spacing and visual structure (+3)")
    else:
        f_score += 1

    f_score = min(20, f_score)
    breakdown['formatting'] = {
        'score': round(f_score, 1),
        'max': 20,
        'details': "; ".join(f_details)
    }

    # ----------------------------------------------------
    # 2. KEYWORD MATCHING SCORE (Max 25 pts)
    # ----------------------------------------------------
    k_score = 0
    k_details = []
    
    if job_match and job_match.get('job_provided'):
        # Job description was provided -> score based on actual job coverage
        coverage = job_match.get('keyword_coverage_percent', 0)
        # Scaled to 25 points
        k_score = (coverage / 100.0) * 25.0
        k_details.append(f"Matched {len(job_match.get('matched_keywords', []))} keywords from targeted job description ({coverage}% coverage)")
    else:
        # General resume analysis -> score based on core professional keywords & terminology
        common_industry_keywords = [
            'analysis', 'design', 'development', 'management', 'testing',
            'database', 'system', 'cloud', 'security', 'api', 'architecture',
            'performance', 'scalability', 'agile', 'git', 'collaboration'
        ]
        text_lower = resume_text.lower()
        matched_ind = [kw for kw in common_industry_keywords if re.search(rf'\b{kw}\b', text_lower)]
        coverage_ratio = len(matched_ind) / len(common_industry_keywords)
        k_score = coverage_ratio * 25.0
        k_details.append(f"General industry keyword evaluation: found {len(matched_ind)} standard technical keywords (Job description not provided)")

    k_score = min(25, round(k_score, 1))
    breakdown['keywords'] = {
        'score': k_score,
        'max': 25,
        'details': "; ".join(k_details)
    }

    # ----------------------------------------------------
    # 3. SKILLS MATCHING SCORE (Max 25 pts)
    # ----------------------------------------------------
    s_score = 0
    s_details = []
    skill_count = len(extracted_skills)
    cat_count = len(skill_categories)

    # Base points for skill volume
    if skill_count >= 15:
        s_score += 15
        s_details.append(f"Extensive skill count ({skill_count} detected) (+15)")
    elif skill_count >= 10:
        s_score += 12
        s_details.append(f"Strong skill count ({skill_count} detected) (+12)")
    elif skill_count >= 6:
        s_score += 8
        s_details.append(f"Moderate skill count ({skill_count} detected) (+8)")
    elif skill_count >= 3:
        s_score += 5
        s_details.append(f"Low skill count ({skill_count} detected) (+5)")
    else:
        s_score += 2
        s_details.append(f"Critically few technical skills ({skill_count} detected) (+2)")

    # Diversity points across categories (Max 10 pts)
    if cat_count >= 4:
        s_score += 10
        s_details.append(f"Well-rounded profile across {cat_count} distinct technical domains (+10)")
    elif cat_count >= 2:
        s_score += 6
        s_details.append(f"Skills span {cat_count} categories (+6)")
    elif cat_count == 1:
        s_score += 3
        s_details.append("Skills concentrated in a single category (+3)")

    s_score = min(25, round(s_score, 1))
    breakdown['skills'] = {
        'score': s_score,
        'max': 25,
        'details': "; ".join(s_details)
    }

    # ----------------------------------------------------
    # 4. SECTION COMPLETENESS SCORE (Max 15 pts)
    # ----------------------------------------------------
    sec_score = 0
    sec_details = []
    
    essential_weights = {
        'Education': 3,
        'Technical Skills': 3,
        'Work Experience': 3,
        'Projects': 3,
        'Professional Summary': 2,
        'Certifications': 1
    }
    
    for sec, pts in essential_weights.items():
        if sec in detected_sections:
            sec_score += pts
            sec_details.append(f"{sec} (+{pts})")
            
    sec_score = min(15, round(sec_score, 1))
    breakdown['sections'] = {
        'score': sec_score,
        'max': 15,
        'details': f"Found sections: {', '.join(sec_details) if sec_details else 'None'}"
    }

    # ----------------------------------------------------
    # 5. CONTACT INFORMATION SCORE (Max 5 pts)
    # ----------------------------------------------------
    c_score = 0
    c_details = []
    
    if contact_info.get('email'):
        c_score += 2
        c_details.append("Valid email (+2)")
    if contact_info.get('phone'):
        c_score += 2
        c_details.append("Valid phone number (+2)")
    if contact_info.get('name'):
        c_score += 1
        c_details.append("Candidate name (+1)")

    c_score = min(5, round(c_score, 1))
    breakdown['contact'] = {
        'score': c_score,
        'max': 5,
        'details': "; ".join(c_details) if c_details else "No contact information detected"
    }

    # ----------------------------------------------------
    # 6. READABILITY SCORE (Max 10 pts)
    # ----------------------------------------------------
    r_score = 0
    r_details = []
    
    # Action verbs count (up to 4 pts)
    text_lower = resume_text.lower()
    verbs_found = [v for v in ACTION_VERBS if re.search(rf'\b{v}\b', text_lower)]
    if len(verbs_found) >= 6:
        r_score += 4
        r_details.append(f"Strong use of impact action verbs ({len(verbs_found)} distinct verbs found) (+4)")
    elif len(verbs_found) >= 3:
        r_score += 2
        r_details.append(f"Moderate action verb usage ({len(verbs_found)} found) (+2)")
    else:
        formatting_issues.append("Low usage of strong action verbs (e.g., Developed, Architected, Spearheaded).")

    # Average sentence length (up to 3 pts)
    sentences = re.split(r'[\.\!\?]\s+', resume_text)
    valid_sentences = [s for s in sentences if len(s.split()) >= 4]
    if valid_sentences:
        avg_len = sum(len(s.split()) for s in valid_sentences) / len(valid_sentences)
        if 8 <= avg_len <= 22:
            r_score += 3
            r_details.append(f"Well-paced sentence structure (avg {round(avg_len, 1)} words/sentence) (+3)")
        elif avg_len < 8:
            r_score += 2
            r_details.append("Sentences are quite short (+2)")
        else:
            r_score += 1
            formatting_issues.append("Sentences are overly long and complex. ATS and recruiters favor concise points.")
    else:
        r_score += 1

    # Text structure / clean paragraphs (up to 3 pts)
    paragraphs = [p for p in resume_text.split('\n\n') if p.strip()]
    if len(paragraphs) >= 4:
        r_score += 3
        r_details.append("Well-segmented content paragraphs (+3)")
    else:
        r_score += 1

    r_score = min(10, round(r_score, 1))
    breakdown['readability'] = {
        'score': r_score,
        'max': 10,
        'details': "; ".join(r_details)
    }

    # ----------------------------------------------------
    # TOTAL SCORE CALCULATION
    # ----------------------------------------------------
    total = sum(b['score'] for b in breakdown.values())
    total = max(5.0, min(100.0, round(total, 1)))

    if total >= 80:
        interpretation = "Excellent ATS Compatibility"
        interpretation_desc = "Your resume exhibits strong structure, comprehensive technical skills, and clean ATS-friendly formatting."
    elif total >= 65:
        interpretation = "Good ATS Compatibility"
        interpretation_desc = "Your resume passes most ATS filters, with minor room for improvement in keywords or section structure."
    elif total >= 45:
        interpretation = "Fair - Needs Optimization"
        interpretation_desc = "Your resume has notable gaps in keywords, section structure, or formatting that may cause parsing issues."
    else:
        interpretation = "Poor - High Risk of ATS Rejection"
        interpretation_desc = "Critical ATS parsing barriers detected (missing vital sections, insufficient keywords, or structural issues)."

    return {
        'total_score': total,
        'score_breakdown': breakdown,
        'interpretation': interpretation,
        'interpretation_desc': interpretation_desc,
        'formatting_issues': formatting_issues
    }
