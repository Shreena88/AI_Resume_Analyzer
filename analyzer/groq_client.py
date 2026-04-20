import json
import logging
import os

logger = logging.getLogger(__name__)

FALLBACK = {
    "missing_skills": [],
    "weak_areas": [],
    "suggestions": [],
    "improved_resume_points": [],
    "error": "",
}


def get_suggestions(resume_text: str, job_text: str) -> dict:
    """Call Groq API and return parsed JSON suggestions dict."""
    api_key = os.environ.get("GROQ_API_KEY", "")
    if not api_key:
        return {**FALLBACK, "error": "GROQ_API_KEY not set."}

    prompt = f"""You are a professional resume coach. Analyze the resume against the job description below and return ONLY a JSON object with these exact keys:
- missing_skills: list of skills in the job description not found in the resume
- weak_areas: list of areas where the resume is weak relative to the job
- suggestions: list of actionable suggestions to improve the resume
- improved_resume_points: list of rewritten bullet points that would strengthen the resume

Resume:
{resume_text[:3000]}

Job Description:
{job_text[:3000]}

Return only valid JSON, no markdown, no explanation."""

    try:
        from groq import Groq
        client = Groq(api_key=api_key)
        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[{"role": "user", "content": prompt}],
            timeout=30,
        )
        raw = response.choices[0].message.content.strip()
        # Strip markdown code fences if present
        if raw.startswith("```"):
            raw = raw.split("```")[1]
            if raw.startswith("json"):
                raw = raw[4:]
        return json.loads(raw)
    except json.JSONDecodeError as e:
        logger.error("Groq response not valid JSON: %s", e)
        return {**FALLBACK, "error": "Invalid JSON response from AI."}
    except Exception as e:
        logger.error("Groq API error: %s", e)
        return {**FALLBACK, "error": str(e)}
