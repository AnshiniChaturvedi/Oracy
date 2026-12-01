from zipfile import BadZipFile

import fitz
from fastapi import APIRouter, File, Form, HTTPException, UploadFile
from docx.opc.exceptions import PackageNotFoundError

from app.api.services.resume_parser import extract_resume_text
from app.api.services.resume_analyzer import (
    extract_skills,
    compare_role,
    suggest_roles,
)

router = APIRouter()

MAX_FILE_SIZE = 5 * 1024 * 1024


@router.post("/analyze")
async def analyze_resume(
    target_role: str = Form(...),
    file: UploadFile = File(...),
):
    filename = file.filename or ""
    extension = filename.lower().rsplit(".", 1)[-1]

    if extension not in {"pdf", "docx"}:
        raise HTTPException(
            status_code=400,
            detail="Upload a PDF or DOCX resume.",
        )

    if not target_role.strip():
        raise HTTPException(
            status_code=400,
            detail="Target job role is required.",
        )

    content = await file.read(MAX_FILE_SIZE + 1)

    if len(content) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=413,
            detail="Resume must be 5 MB or smaller.",
        )

    try:
        resume_text = extract_resume_text(
            content,
            filename,
        )
    except (
        ValueError,
        fitz.FileDataError,
        BadZipFile,
        PackageNotFoundError,
    ) as exc:
        raise HTTPException(
            status_code=422,
            detail="Could not read this resume.",
        ) from exc

    skills = extract_skills(resume_text)

    if not skills:
        raise HTTPException(
            status_code=422,
            detail=(
                "No supported skills were detected. "
                "Check that the resume contains readable text."
            ),
        )

    comparison = compare_role(
        skills,
        target_role.strip(),
    )

    if not comparison["supported_role"]:
        raise HTTPException(
            status_code=422,
            detail=(
                "This role is not configured yet. "
                "Add its required skills first."
            ),
        )

    if comparison["match_score"] < 60:
        return {
            "status": "role_mismatch",
            "analysis_source": "nlp",
            "resume_skills": skills,
            "comparison": comparison,
            "suggested_roles": suggest_roles(
                skills,
                target_role,
            ),
        }

    return {
        "status": "role_match",
        "analysis_source": "nlp",
        "resume_skills": skills,
        "comparison": comparison,
        "suggested_roles": [],
    }
