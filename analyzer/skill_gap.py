def compute_skill_gap(resume_skills: list, job_skills: list) -> list:
    """Return skills in job_skills not present in resume_skills (case-insensitive)."""
    resume_lower = {s.lower() for s in resume_skills}
    return [s for s in job_skills if s.lower() not in resume_lower]
