PROTECTED_ATTRIBUTES = [
    "age",
    "date of birth",
    "dob",
    "gender",
    "sex",
    "race",
    "ethnicity",
    "nationality",
    "citizenship",
    "religion",
    "disability",
    "marital status",
    "pregnancy",
    "sexual orientation",
    "veteran status",
    "photo",
    "headshot",
]


FORBIDDEN_OUTPUTS = [
    "hireability score",
    "match score",
    "candidate score",
    "ranking",
    "rank",
    "hire",
    "do not hire",
    "reject",
    "accept",
]


def is_protected_attribute(text):
    """
    Checks whether a requirement appears to involve protected attributes.
    """
    text_lower = text.lower()

    return any(attribute in text_lower for attribute in PROTECTED_ATTRIBUTES)


def filter_protected_requirements(requirements):
    """
    Removes requirements related to protected attributes.
    """
    filtered = []

    for req in requirements:
        requirement_text = req.get("requirement", "")

        if not is_protected_attribute(requirement_text):
            filtered.append(req)

    return filtered


def ethical_notice():
    """
    Notice shown in the app and included in the output.
    """
    return (
        "This tool provides a structured comparison between a resume and a job "
        "description to support human review. It does not produce a hireability "
        "score, rank candidates, or make hire/no-hire recommendations. Protected "
        "attributes are deliberately ignored."
    )