import re
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

# Comprehensive built-in English stopwords list
STOPWORDS = set([
    'a', 'about', 'above', 'after', 'again', 'against', 'all', 'am', 'an', 'and', 'any', 'are', 'aren\'t',
    'as', 'at', 'be', 'because', 'been', 'before', 'being', 'below', 'between', 'both', 'but', 'by',
    'can', 'cannot', 'could', 'couldn\'t', 'did', 'didn\'t', 'do', 'does', 'doesn\'t', 'doing', 'don\'t',
    'down', 'during', 'each', 'few', 'for', 'from', 'further', 'had', 'hadn\'t', 'has', 'hasn\'t', 'have',
    'haven\'t', 'having', 'he', 'he\'d', 'he\'ll', 'he\'s', 'her', 'here', 'here\'s', 'hers', 'herself',
    'him', 'himself', 'his', 'how', 'how\'s', 'i', 'i\'d', 'i\'ll', 'i\'m', 'i\'ve', 'if', 'in', 'into',
    'is', 'isn\'t', 'it', 'it\'s', 'its', 'itself', 'let\'s', 'me', 'more', 'most', 'mustn\'t', 'my',
    'myself', 'no', 'nor', 'not', 'of', 'off', 'on', 'once', 'only', 'or', 'other', 'ought', 'our',
    'ours', 'ourselves', 'out', 'over', 'own', 'same', 'shan\'t', 'she', 'she\'d', 'she\'ll', 'she\'s',
    'should', 'shouldn\'t', 'so', 'some', 'such', 'than', 'that', 'that\'s', 'the', 'their', 'theirs',
    'them', 'themselves', 'then', 'there', 'there\'s', 'these', 'they', 'they\'d', 'they\'ll', 'they\'re',
    'they\'ve', 'this', 'those', 'through', 'to', 'too', 'under', 'until', 'up', 'very', 'was', 'wasn\'t',
    'we', 'we\'d', 'we\'ll', 'we\'re', 'we\'ve', 'were', 'weren\'t', 'what', 'what\'s', 'when', 'when\'s',
    'where', 'where\'s', 'which', 'while', 'who', 'who\'s', 'whom', 'why', 'why\'s', 'with', 'won\'t',
    'would', 'wouldn\'t', 'you', 'you\'d', 'you\'ll', 'you\'re', 'you\'ve', 'your', 'yours', 'yourself',
    'yourselves', 'will', 'shall', 'may', 'might', 'must', 'can', 'could', 'would', 'should',
    'work', 'job', 'role', 'team', 'company', 'candidate', 'experience', 'years', 'looking', 'required'
])

def preprocess_text(text):
    if not text:
        return ""
    # Lowercase
    text = text.lower()
    # Replace symbols and punctuation with space, preserving alphanumeric and tech tokens
    text = re.sub(r'[^a-zA-Z0-9\+\#\.\s]', ' ', text)
    # Remove extra spaces
    text = re.sub(r'\s+', ' ', text).strip()
    return text

def extract_keywords_from_text(text, max_keywords=30):
    """
    Extracts significant keywords from text by filtering stopwords and ranking frequencies.
    """
    words = preprocess_text(text).split()
    filtered = [w for w in words if len(w) > 2 and w not in STOPWORDS and not w.isdigit()]
    
    # Calculate frequency
    freq = {}
    for w in filtered:
        freq[w] = freq.get(w, 0) + 1
        
    sorted_keywords = sorted(freq.items(), key=lambda x: x[1], reverse=True)
    return [k[0] for k in sorted_keywords[:max_keywords]]

def match_job_description(resume_text, job_description):
    """
    Compares resume against job description using TF-IDF and Cosine Similarity.
    Identifies matched keywords and missing keywords.
    """
    if not job_description or not job_description.strip():
        return {
            'job_provided': False,
            'similarity_score': None,
            'matched_keywords': [],
            'missing_keywords': [],
            'keyword_coverage_percent': 0,
            'message': 'No job description provided for targeted matching.'
        }
        
    # Preprocess texts
    clean_resume = preprocess_text(resume_text)
    clean_jd = preprocess_text(job_description)
    
    # Extract significant JD keywords
    jd_keywords = extract_keywords_from_text(job_description, max_keywords=35)
    
    # Check keyword presence in resume
    matched_keywords = []
    missing_keywords = []
    
    resume_words_set = set(clean_resume.split())
    
    for kw in jd_keywords:
        if kw in resume_words_set or kw in clean_resume:
            matched_keywords.append(kw)
        else:
            missing_keywords.append(kw)
            
    total_jd_keywords = len(jd_keywords)
    coverage_pct = round((len(matched_keywords) / total_jd_keywords * 100), 1) if total_jd_keywords > 0 else 0
    
    # TF-IDF Vectorization & Cosine Similarity
    try:
        vectorizer = TfidfVectorizer(stop_words='english', max_features=1000)
        tfidf_matrix = vectorizer.fit_transform([clean_resume, clean_jd])
        sim_matrix = cosine_similarity(tfidf_matrix[0:1], tfidf_matrix[1:2])
        cosine_sim = float(sim_matrix[0][0])
        # Convert to 0-100 percentage
        similarity_score = round(cosine_sim * 100, 1)
    except Exception:
        # Fallback to coverage if vectorizer encounters sparse vocabulary
        similarity_score = coverage_pct

    return {
        'job_provided': True,
        'similarity_score': similarity_score,
        'matched_keywords': matched_keywords,
        'missing_keywords': missing_keywords,
        'keyword_coverage_percent': coverage_pct,
        'total_jd_keywords': total_jd_keywords
    }
