import re

SKILLS_DATABASE = {
    'Programming Languages': [
        'Python', 'Java', 'C', 'C++', 'C#', 'JavaScript', 'TypeScript', 'Go', 'Rust',
        'Ruby', 'PHP', 'Swift', 'Kotlin', 'R', 'MATLAB', 'Scala', 'Perl', 'Shell', 'Bash'
    ],
    'Web & Full Stack': [
        'HTML', 'HTML5', 'CSS', 'CSS3', 'React', 'Angular', 'Vue.js', 'Node.js',
        'Express.js', 'Django', 'Flask', 'Spring Boot', 'Bootstrap', 'Tailwind CSS',
        'jQuery', 'REST API', 'GraphQL', 'FastAPI', 'ASP.NET'
    ],
    'Databases': [
        'SQL', 'MySQL', 'PostgreSQL', 'MongoDB', 'SQLite', 'Oracle', 'Redis',
        'Cassandra', 'Firebase', 'DynamoDB', 'MariaDB'
    ],
    'AI, ML & Data Science': [
        'Machine Learning', 'Deep Learning', 'Artificial Intelligence', 'Natural Language Processing',
        'NLP', 'Computer Vision', 'TensorFlow', 'PyTorch', 'Keras', 'Scikit-learn',
        'Pandas', 'NumPy', 'Matplotlib', 'Seaborn', 'OpenCV', 'Neural Networks',
        'Data Analysis', 'Data Visualization', 'Big Data', 'Hadoop', 'Spark'
    ],
    'Cloud & DevOps': [
        'AWS', 'Azure', 'GCP', 'Google Cloud', 'Docker', 'Kubernetes', 'Jenkins',
        'CI/CD', 'Terraform', 'Ansible', 'Linux', 'Git', 'GitHub', 'GitLab', 'Bitbucket'
    ],
    'Tools & Frameworks': [
        'Jira', 'Agile', 'Scrum', 'VS Code', 'Postman', 'Swagger', 'Figma',
        'Excel', 'PowerPoint', 'Power BI', 'Tableau'
    ],
    'Computer Science Fundamentals': [
        'Data Structures', 'Algorithms', 'OOP', 'Object Oriented Programming',
        'Operating Systems', 'Computer Networks', 'DBMS', 'Database Management',
        'Software Engineering', 'System Design'
    ],
    'Soft Skills': [
        'Leadership', 'Communication', 'Teamwork', 'Problem Solving',
        'Critical Thinking', 'Time Management', 'Project Management'
    ]
}

def extract_skills(text):
    """
    Extracts skills strictly matching the standardized skills database.
    Does not hallucinate skills.
    Returns:
    - extracted_skills: list of unique detected skill names
    - skill_categories: dict mapping category name to list of skills found
    - total_skills_count: total number of unique skills detected
    """
    extracted_skills = []
    skill_categories = {}
    
    if not text:
        return {
            'extracted_skills': [],
            'skill_categories': {},
            'total_skills_count': 0
        }
        
    text_lower = text.lower()
    
    for category, skills in SKILLS_DATABASE.items():
        found_in_category = []
        for skill in skills:
            # Word boundary matching to prevent false positives like 'C' in 'CAT' or 'R' in 'RED'
            skill_escaped = re.escape(skill.lower())
            
            # Special case for C, R, C++
            if skill.lower() in ['c', 'r']:
                pattern = rf'(?:\b|\W){skill_escaped}(?:\b|\W)'
            elif skill.lower() in ['c++', 'c#']:
                pattern = rf'(?:\b|\W){re.escape(skill.lower())}(?:\b|\W)'
            else:
                pattern = rf'\b{skill_escaped}\b'
                
            if re.search(pattern, text_lower):
                found_in_category.append(skill)
                if skill not in extracted_skills:
                    extracted_skills.append(skill)
                    
        if found_in_category:
            skill_categories[category] = sorted(found_in_category)
            
    return {
        'extracted_skills': sorted(extracted_skills),
        'skill_categories': skill_categories,
        'total_skills_count': len(extracted_skills)
    }
