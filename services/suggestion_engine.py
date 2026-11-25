def generate_suggestions(contact_info, detected_sections, missing_sections, 
                         extracted_skills, formatting_issues, ats_score, 
                         score_breakdown, job_match=None):
    """
    Generates tailored, actionable suggestions based on actual analysis findings.
    Suggestions are categorized into: Critical, Important, and Recommended.
    """
    suggestions = []
    
    # ---------------------------------------------------------
    # 1. CRITICAL SUGGESTIONS (Must fix to pass basic filters)
    # ---------------------------------------------------------
    
    # Contact info gaps
    if not contact_info.get('email'):
        suggestions.append({
            'category': 'Critical',
            'impact': 'High',
            'title': 'Add a Professional Email Address',
            'description': 'ATS systems could not find a valid email address. Recruiters require email for automated interview scheduling.'
        })
        
    if not contact_info.get('phone'):
        suggestions.append({
            'category': 'Critical',
            'impact': 'High',
            'title': 'Add a Valid Phone Number',
            'description': 'No contact phone number was detected. Ensure standard format (e.g. +91 9876543210).'
        })
        
    if 'Technical Skills' in missing_sections and len(extracted_skills) < 4:
        suggestions.append({
            'category': 'Critical',
            'impact': 'High',
            'title': 'Create a Dedicated "Technical Skills" Section',
            'description': 'Your resume lacks a clearly headed Skills section. Create an explicit "Technical Skills" heading with categorized technologies.'
        })

    if 'Work Experience' in missing_sections and 'Projects' in missing_sections:
        suggestions.append({
            'category': 'Critical',
            'impact': 'High',
            'title': 'Add Work Experience or Key Projects',
            'description': 'Neither Work Experience nor Projects sections were detected. ATS parsers strongly weigh practical project delivery.'
        })

    # ---------------------------------------------------------
    # 2. IMPORTANT SUGGESTIONS (Should fix for competitive edge)
    # ---------------------------------------------------------
    
    if 'Education' in missing_sections:
        suggestions.append({
            'category': 'Important',
            'impact': 'Medium',
            'title': 'Include an Education Section',
            'description': 'Add your university degree, branch (e.g. B.Tech CSE AI & ML), graduation year, and CGPA/percentage.'
        })
        
    if 'Professional Summary' in missing_sections:
        suggestions.append({
            'category': 'Important',
            'impact': 'Medium',
            'title': 'Add a 2-3 Line Professional Summary',
            'description': 'A concise Career Objective or Professional Summary at the top helps recruiters immediately gauge your core technical focus.'
        })
        
    # Job description keyword gaps
    if job_match and job_match.get('job_provided'):
        missing_kw = job_match.get('missing_keywords', [])
        if missing_kw:
            top_missing = missing_kw[:6]
            suggestions.append({
                'category': 'Important',
                'impact': 'High',
                'title': f'Incorporate Target Job Keywords ({len(missing_kw)} missing)',
                'description': f'Your resume is missing keywords from the job description: {", ".join(top_missing)}. Add them where you have genuine experience.'
            })
            
    # Skill volume
    if len(extracted_skills) < 8:
        suggestions.append({
            'category': 'Important',
            'impact': 'Medium',
            'title': 'Expand Your Technical Stack',
            'description': f'Only {len(extracted_skills)} technical skills were detected. Add related tools, libraries, databases, and version control tools (Git/GitHub).'
        })

    # ---------------------------------------------------------
    # 3. RECOMMENDED SUGGESTIONS (Refinements for polish)
    # ---------------------------------------------------------
    
    if 'Certifications' in missing_sections:
        suggestions.append({
            'category': 'Recommended',
            'impact': 'Low',
            'title': 'Highlight Relevant Certifications',
            'description': 'Add certifications from Coursera, NPTEL, AWS, Google, or HackerRank to validate specialized skills.'
        })
        
    if not contact_info.get('linkedin'):
        suggestions.append({
            'category': 'Recommended',
            'impact': 'Low',
            'title': 'Include LinkedIn Profile Link',
            'description': 'Adding your LinkedIn profile URL (e.g. linkedin.com/in/username) provides recruiters a quick way to view verified endorsements.'
        })
        
    if not contact_info.get('github'):
        suggestions.append({
            'category': 'Recommended',
            'impact': 'Low',
            'title': 'Include GitHub Repository Link',
            'description': 'For software and AI/ML engineering roles, sharing your GitHub profile showcases actual code repositories.'
        })

    # Formatting issues
    for issue in formatting_issues:
        suggestions.append({
            'category': 'Important',
            'impact': 'Medium',
            'title': 'Formatting Optimization',
            'description': issue
        })

    # If already high score and few suggestions, provide encouraging tip
    if ats_score >= 85 and len(suggestions) <= 2:
        suggestions.append({
            'category': 'Recommended',
            'impact': 'Low',
            'title': 'Tailor Resume for Specific Roles',
            'description': 'Your overall resume structure is solid. Continue tailoring project descriptions to mirror specific company job descriptions.'
        })

    return suggestions
