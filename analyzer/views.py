import logging
import os

from django.conf import settings
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render

logger = logging.getLogger(__name__)

from .groq_client import get_suggestions
from .matcher import compute_similarity
from .models import AnalysisResult, JobDescription, Resume
from .parser import ParserError, extract_text
from .skill_extractor import extract_skills
from .skill_gap import compute_skill_gap

ALLOWED_EXTENSIONS = {'.pdf', '.docx'}


def upload_view(request):
    if request.method == 'GET':
        return render(request, 'analyzer/upload.html')

    uploaded_file = request.FILES.get('resume')
    job_title = request.POST.get('job_title', '').strip()
    job_description = request.POST.get('job_description', '').strip()

    # --- Validation ---
    if not uploaded_file:
        return render(request, 'analyzer/upload.html', {'error': 'No file was submitted.'})

    _, ext = os.path.splitext(uploaded_file.name)
    if ext.lower() not in ALLOWED_EXTENSIONS:
        return render(request, 'analyzer/upload.html', {
            'error': 'Unsupported file format. Please upload a PDF or DOCX file.'
        })

    if uploaded_file.size > settings.MAX_UPLOAD_SIZE:
        return render(request, 'analyzer/upload.html', {
            'error': 'File size exceeds the 5MB limit. Please upload a smaller file.'
        })

    if not job_description:
        return render(request, 'analyzer/upload.html', {'error': 'Job description is required.'})

    # --- Pipeline (atomic) ---
    try:
        with transaction.atomic():
            resume = Resume(file=uploaded_file, extracted_text='')
            resume.save()

            resume_text = extract_text(resume.file.path, ext.lstrip('.'))
            resume.extracted_text = resume_text
            resume.save()

            job = JobDescription(
                title=job_title or 'Untitled',
                description=job_description,
            )
            job.save()

            resume_skills = extract_skills(resume_text)
            job_skills = extract_skills(job_description)
            score = compute_similarity(resume_text, job_description)
            gap = compute_skill_gap(resume_skills, job_skills)
            suggestions = get_suggestions(resume_text, job_description)

            result = AnalysisResult(
                resume=resume,
                job=job,
                score=score,
                suggestions={
                    'resume_skills': resume_skills,
                    'job_skills': job_skills,
                    'skill_gap': gap,
                    **suggestions,
                },
            )
            result.save()

        return redirect('results', result_id=result.id)

    except ParserError as e:
        logger.exception("ParserError during analysis")
        return render(request, 'analyzer/upload.html', {'error': str(e)})
    except Exception as e:
        logger.exception("Unexpected error during analysis")
        return render(request, 'analyzer/upload.html', {
            'error': f'Analysis failed: {e}'
        })


def results_view(request, result_id):
    result = get_object_or_404(AnalysisResult, id=result_id)
    s = result.suggestions
    return render(request, 'analyzer/results.html', {
        'result': result,
        'score': result.score,
        'resume_skills': s.get('resume_skills', []),
        'job_skills': s.get('job_skills', []),
        'skill_gap': s.get('skill_gap', []),
        'missing_skills': s.get('missing_skills', []),
        'weak_areas': s.get('weak_areas', []),
        'suggestions': s.get('suggestions', []),
        'improved_resume_points': s.get('improved_resume_points', []),
        'ai_error': s.get('error', ''),
    })
