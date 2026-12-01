from app.api.services.resume_analyzer import (
    compare_role,
    extract_skills,
    suggest_roles,
)


def test_extract_skills_matches_phrases_and_aliases():
    skills = extract_skills(
        "Python, SQL, PowerBI, JS, and scikit learn; "
        "not just Pythonic code."
    )

    assert skills == [
        "javascript",
        "power bi",
        "python",
        "scikit-learn",
        "sql",
    ]


def test_compare_role_returns_match_and_missing_skills():
    comparison = compare_role(
        ["python", "fastapi", "sql"],
        "Python Developer",
    )

    assert comparison == {
        "supported_role": True,
        "target_role": "Python Developer",
        "match_score": 50,
        "matched_skills": ["fastapi", "python", "sql"],
        "missing_skills": ["django", "git", "rest api"],
        "extracted_skills": ["python", "fastapi", "sql"],
    }


def test_compare_role_identifies_unsupported_role():
    assert compare_role([], "Product Manager")["supported_role"] is False


def test_suggest_roles_returns_only_matching_roles():
    suggestions = suggest_roles(
        ["python", "sql", "pandas", "statistics"],
        "Python Developer",
    )

    assert suggestions
    assert suggestions[0]["role"] == "Data Analyst"
    assert suggestions[0]["match_score"] == 57
