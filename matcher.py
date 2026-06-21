import re
from collections import Counter
from guardrails import filter_protected_requirements, ethical_notice


REQUIREMENT_KEYWORDS = [
    "required",
    "requirement",
    "must have",
    "must-have",
    "minimum",
    "experience",
    "years",
    "proficient",
    "strong",
    "knowledge",
    "familiarity",
    "ability to",
    "responsible for",
    "qualification",
    "skills",
]

PREFERRED_KEYWORDS = [
    "preferred",
    "nice to have",
    "nice-to-have",
    "bonus",
    "plus",
    "desired",
]


COMMON_STOPWORDS = {
    "the", "and", "or", "a", "an", "to", "of", "in", "with", "for", "on", "at",
    "by", "from", "as", "is", "are", "be", "will", "you", "your", "we", "our",
    "this", "that", "have", "has", "using", "use", "work", "working", "role",
    "candidate", "applicant", "job", "position", "team", "company", "skills",
}


def split_into_sentences(text):
    """
    Splits text into sentence-like chunks.
    """
    text = re.sub(r"\s+", " ", text.strip())
    sentences = re.split(r"(?<=[.!?])\s+|\n+", text)
    return [s.strip() for s in sentences if len(s.strip()) > 10]


def extract_years_requirement(text):
    """
    Finds year-based requirements such as '5+ years'.
    """
    pattern = r"(\d+)\+?\s*(?:years|yrs)"
    match = re.search(pattern, text.lower())

    if match:
        return int(match.group(1))

    return None


def extract_resume_years(text):
    """
    Looks for years of experience mentioned in resume text.
    """
    years = []

    for match in re.finditer(r"(\d+)\+?\s*(?:years|yrs)", text.lower()):
        years.append(int(match.group(1)))

    return max(years) if years else None


def tokenize(text):
    """
    Converts text into useful lowercase tokens.
    """
    words = re.findall(r"[a-zA-Z0-9+#.]+", text.lower())
    return [w for w in words if w not in COMMON_STOPWORDS and len(w) > 1]


def extract_requirements(job_description):
    """
    Extracts actual required and preferred requirements from the job description.
    Skips section headings, posting logistics, background checks, and protected attributes.
    """
    lines = [line.strip() for line in job_description.splitlines() if line.strip()]
    requirements = []
    current_type = "required"

    skip_exact_headings = {
        "qualifications",
        "required qualifications",
        "preferred qualifications",
        "background check requirements",
        "responsibilities",
        "overview",
        "about the role",
        "about us",
    }

    skip_phrases = [
        "this position will be open",
        "applications accepted",
        "background check",
        "security screening",
        "upon hire",
        "every two years thereafter",
        "equal opportunity",
        "accommodation",
        "benefits",
        "compensation",
        "we are seeking",
        "the ideal candidate",
        "this role is critical",
    ]

    for line in lines:
        clean = re.sub(r"^\s*[-*•]\s*", "", line).strip()
        clean = re.sub(r"^\s*\d+[\).]\s*", "", clean).strip()
        clean_lower = clean.lower()

        if clean_lower in skip_exact_headings:
            if "preferred" in clean_lower:
                current_type = "preferred"
            elif "required" in clean_lower:
                current_type = "required"
            continue

        if any(phrase in clean_lower for phrase in skip_phrases):
            continue

        if len(clean.split()) < 4:
            continue

        if any(keyword in clean_lower for keyword in PREFERRED_KEYWORDS):
            current_type = "preferred"

        looks_like_requirement = (
            line.startswith(("-", "*", "•"))
            or re.match(r"^\d+[\).]", line)
            or any(keyword in clean_lower for keyword in REQUIREMENT_KEYWORDS)
            or "degree" in clean_lower
            or "experience" in clean_lower
        )

        if looks_like_requirement:
            requirements.append({
                "requirement": clean,
                "type": current_type
            })

    if not requirements:
        for sentence in split_into_sentences(job_description):
            sentence_lower = sentence.lower()

            if any(phrase in sentence_lower for phrase in skip_phrases):
                continue

            if any(keyword in sentence_lower for keyword in REQUIREMENT_KEYWORDS + PREFERRED_KEYWORDS):
                requirement_type = (
                    "preferred"
                    if any(keyword in sentence_lower for keyword in PREFERRED_KEYWORDS)
                    else "required"
                )

                requirements.append({
                    "requirement": sentence,
                    "type": requirement_type
                })

    return filter_protected_requirements(requirements)


def find_evidence(requirement, resume_text, max_evidence=3):
    """
    Finds resume sentences with overlapping keywords.
    """
    requirement_tokens = set(tokenize(requirement))
    resume_sentences = split_into_sentences(resume_text)

    scored_sentences = []

    for sentence in resume_sentences:
        sentence_tokens = set(tokenize(sentence))
        overlap = requirement_tokens.intersection(sentence_tokens)

        if overlap:
            scored_sentences.append((len(overlap), sentence))

    scored_sentences.sort(reverse=True, key=lambda item: item[0])

    return [
        sentence[:250] + "..."
        if len(sentence) > 250
        else sentence
        for _, sentence in scored_sentences[:max_evidence]
    ]


def classify_requirement(requirement, resume_text, evidence):
    """
    Classifies each requirement as met, partial, or gap.
    """
    requirement_tokens = set(tokenize(requirement))
    resume_tokens = set(tokenize(resume_text))
    overlap = requirement_tokens.intersection(resume_tokens)

    overlap_ratio = len(overlap) / max(len(requirement_tokens), 1)

    required_years = extract_years_requirement(requirement)
    resume_years = extract_resume_years(resume_text)

    if required_years is not None:

        if resume_years is not None:

            if resume_years >= required_years:
                return "met", "high"

            return "partial", "medium"

        # no explicit years found but evidence exists
        if evidence:
            return "partial", "low"

        return "gap", "high"

    if not evidence:
        return "gap", "high"

    if overlap_ratio >= 0.45:
        return "met", "high"

    if overlap_ratio >= 0.20:
        return "partial", "medium"

    return "partial", "low"


def extract_strengths_beyond_jd(resume_text, job_description):
    """
    Finds notable resume items not strongly represented in the JD.
    """
    jd_tokens = set(tokenize(job_description))

    strength_signals = [
        "led",
        "managed",
        "built",
        "designed",
        "automated",
        "optimized",
        "reduced",
        "improved",
        "deployed",
        "published",
        "award",
        "certified",
        "certification",
    ]

    strengths = []

    for sentence in split_into_sentences(resume_text):
        sentence_lower = sentence.lower()
        sentence_tokens = set(tokenize(sentence))

        has_strength_signal = any(signal in sentence_lower for signal in strength_signals)
        overlap_with_jd = len(sentence_tokens.intersection(jd_tokens))

        if has_strength_signal and overlap_with_jd <= 2:
            strengths.append(sentence)

    return strengths[:5]


def analyze_match(resume_text, job_description):
    """
    Main function that compares a resume against a JD.
    """
    requirements = extract_requirements(job_description)

    analyzed_requirements = []

    required_total = 0
    required_met = 0
    preferred_total = 0
    preferred_met = 0

    for req in requirements:
        requirement_text = req["requirement"]
        requirement_type = req["type"]

        evidence = find_evidence(requirement_text, resume_text)
        status, confidence = classify_requirement(requirement_text, resume_text, evidence)

        if requirement_type == "required":
            required_total += 1
            if status == "met":
                required_met += 1

        if requirement_type == "preferred":
            preferred_total += 1
            if status == "met":
                preferred_met += 1

        analyzed_requirements.append({
            "requirement": requirement_text,
            "type": requirement_type,
            "status": status,
            "evidence": evidence,
            "confidence": confidence
        })

    return {
        "requirements": analyzed_requirements,
        "strengths_beyond_jd": extract_strengths_beyond_jd(resume_text, job_description),
        "summary": {
            "required_met": required_met,
            "required_total": required_total,
            "preferred_met": preferred_met,
            "preferred_total": preferred_total
        },
        "notes": ethical_notice()
    }