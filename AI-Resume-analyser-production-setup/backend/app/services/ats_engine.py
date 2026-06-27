import math
import re
from collections import Counter

STOPWORDS = {
    "a", "an", "and", "are", "as", "at", "be", "by", "for", "from", "in", "is",
    "it", "of", "on", "or", "that", "the", "to", "with", "you", "your", "our",
    "we", "will", "this", "role", "candidate", "experience", "work", "team"
}

SECTION_KEYWORDS = {
    "summary": ["summary", "profile", "objective"],
    "experience": ["experience", "employment", "work history"],
    "education": ["education", "degree", "university", "college"],
    "skills": ["skills", "technologies", "technical skills"],
    "projects": ["projects", "portfolio"],
}


def normalize_tokens(text):
    return [
        token
        for token in re.findall(r"[a-zA-Z][a-zA-Z0-9+#.\-]{1,}", text.lower())
        if token not in STOPWORDS and len(token) > 2
    ]


def extract_keywords(text, limit=35):
    tokens = normalize_tokens(text)
    phrases = re.findall(r"\b[a-zA-Z][a-zA-Z0-9+#.\-]+(?:\s+[a-zA-Z][a-zA-Z0-9+#.\-]+){1,2}\b", text.lower())
    phrase_counts = Counter(
        phrase for phrase in phrases if not any(word in STOPWORDS for word in phrase.split())
    )
    token_counts = Counter(tokens)
    keywords = [word for word, _ in phrase_counts.most_common(12)]
    for word, _ in token_counts.most_common(limit):
        if word not in keywords:
            keywords.append(word)
    return keywords[:limit]


def cosine_similarity(left_tokens, right_tokens):
    left = Counter(left_tokens)
    right = Counter(right_tokens)
    common = set(left) & set(right)
    numerator = sum(left[key] * right[key] for key in common)
    left_norm = math.sqrt(sum(value * value for value in left.values()))
    right_norm = math.sqrt(sum(value * value for value in right.values()))
    if not left_norm or not right_norm:
        return 0
    return numerator / (left_norm * right_norm)


def section_score(text):
    lower = text.lower()
    found = {
        section: any(keyword in lower for keyword in keywords)
        for section, keywords in SECTION_KEYWORDS.items()
    }
    score = round((sum(found.values()) / len(SECTION_KEYWORDS)) * 100)
    return score, found


def formatting_score(text):
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    score = 100
    if len(lines) < 8:
        score -= 20
    if len(text.split()) < 250:
        score -= 20
    if sum(1 for char in text if ord(char) > 127) > len(text) * 0.08:
        score -= 15
    if "|" in text:
        score -= 10
    if not re.search(r"[-*•]\s+\w+", text):
        score -= 8
    return max(0, min(100, score))


def analyze_resume(resume_text, job_description=""):
    resume_tokens = normalize_tokens(resume_text)
    jd_tokens = normalize_tokens(job_description or "")
    jd_keywords = extract_keywords(job_description, 40) if job_description else []
    resume_keyword_set = set(extract_keywords(resume_text, 80))
    matched = [keyword for keyword in jd_keywords if keyword in resume_text.lower()]
    missing = [keyword for keyword in jd_keywords if keyword not in resume_text.lower()]

    keyword_score = round((len(matched) / max(len(jd_keywords), 1)) * 100) if jd_keywords else round(min(len(resume_keyword_set), 35) / 35 * 100)
    similarity_score = round(cosine_similarity(resume_tokens, jd_tokens) * 100) if jd_tokens else keyword_score
    structure_score, sections = section_score(resume_text)
    format_score = formatting_score(resume_text)

    word_count = len(resume_text.split())
    metrics_count = len(re.findall(r"(\d+%|\$[\d,.]+|\b\d+x\b|\b\d+\+)", resume_text))
    impact_score = min(100, 55 + metrics_count * 8)

    ats_score = round(
        keyword_score * 0.35
        + similarity_score * 0.2
        + structure_score * 0.2
        + format_score * 0.15
        + impact_score * 0.1
    )

    recommendations = []
    if missing[:8]:
        recommendations.append({
            "category": "Keywords",
            "suggestion": "Add relevant job-description keywords naturally: " + ", ".join(missing[:8]),
            "impact": "high",
            "priority": 1,
        })
    if structure_score < 80:
        absent = [name for name, present in sections.items() if not present]
        recommendations.append({
            "category": "Structure",
            "suggestion": "Add clear sections for " + ", ".join(absent),
            "impact": "medium",
            "priority": 2,
        })
    if metrics_count < 3:
        recommendations.append({
            "category": "Impact",
            "suggestion": "Quantify achievements with measurable outcomes such as percentages, revenue, scale, or time saved.",
            "impact": "high",
            "priority": 3,
        })
    if word_count < 250:
        recommendations.append({
            "category": "Content Depth",
            "suggestion": "Expand role descriptions with responsibilities, tools, results, and business context.",
            "impact": "medium",
            "priority": 4,
        })

    return {
        "atsScore": max(0, min(100, ats_score)),
        "matchScore": max(0, min(100, similarity_score)),
        "keywordAnalysis": {
            "jobKeywords": jd_keywords,
            "found": matched,
            "missing": missing,
            "score": keyword_score,
        },
        "sectionAnalysis": sections,
        "scores": {
            "keywords": keyword_score,
            "jobMatch": similarity_score,
            "structure": structure_score,
            "formatting": format_score,
            "impact": impact_score,
        },
        "recommendations": sorted(recommendations, key=lambda item: item["priority"]),
        "resumeStats": {
            "wordCount": word_count,
            "metricsCount": metrics_count,
            "detectedKeywords": sorted(resume_keyword_set)[:50],
        },
    }
