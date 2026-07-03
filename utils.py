import os
import json
import fitz
import google.generativeai as genai
from reportlab.platypus import SimpleDocTemplate, Paragraph
from reportlab.lib.styles import getSampleStyleSheet

from dotenv import load_dotenv

from prompts import (
    RESUME_ANALYSIS_PROMPT,
    JOB_MATCH_PROMPT,
    RESUME_IMPROVEMENT_PROMPT,
    INTERVIEW_PROMPT,
    ROADMAP_PROMPT,
    COVER_LETTER_PROMPT,
    CHAT_PROMPT
)

# =====================================================
# Load Environment Variables
# =====================================================
import os
import streamlit as st
from dotenv import load_dotenv

load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    api_key = st.secrets["GEMINI_API_KEY"]

genai.configure(api_key=api_key)

model = genai.GenerativeModel("gemini-2.5-flash")


# =====================================================
# PDF Text Extraction
# =====================================================

def extract_text_from_pdf(uploaded_file):

    document = fitz.open(
        stream=uploaded_file.read(),
        filetype="pdf"
    )

    text = ""

    for page in document:
        text += page.get_text()

    document.close()

    return text.strip()


# =====================================================
# Generic Gemini Function
# =====================================================

def ask_gemini(prompt):

    response = model.generate_content(prompt)

    return response.text.strip()


# =====================================================
# Safe JSON Parser
# =====================================================

def parse_json_response(response_text):

    try:
        return json.loads(response_text)

    except json.JSONDecodeError:

        cleaned = (
            response_text
            .replace("```json", "")
            .replace("```", "")
            .strip()
        )

        return json.loads(cleaned)


# =====================================================
# Resume Analysis
# =====================================================

def analyze_resume(resume):

    prompt = RESUME_ANALYSIS_PROMPT.format(
        resume=resume
    )

    response = ask_gemini(prompt)

    return parse_json_response(response)


# =====================================================
# Job Match
# =====================================================

def job_match(resume, job):

    prompt = JOB_MATCH_PROMPT.format(
        resume=resume,
        job=job
    )

    response = ask_gemini(prompt)

    return parse_json_response(response)


# =====================================================
# Resume Improvement
# =====================================================

def improve_resume(resume):

    prompt = RESUME_IMPROVEMENT_PROMPT.format(
        resume=resume
    )

    return ask_gemini(prompt)


# =====================================================
# Interview Questions
# =====================================================

def generate_interview_questions(resume):

    prompt = INTERVIEW_PROMPT.format(
        resume=resume
    )

    return ask_gemini(prompt)


# =====================================================
# Career Roadmap
# =====================================================

def generate_roadmap(resume, career):

    prompt = ROADMAP_PROMPT.format(
        resume=resume,
        career=career
    )

    return ask_gemini(prompt)


# =====================================================
# Cover Letter
# =====================================================

def generate_cover_letter(resume, job):

    prompt = COVER_LETTER_PROMPT.format(
        resume=resume,
        job=job
    )

    return ask_gemini(prompt)


# =====================================================
# Chat with Resume
# =====================================================

def chat_with_resume(resume, question):

    prompt = CHAT_PROMPT.format(
        resume=resume,
        question=question
    )

    return ask_gemini(prompt)

def generate_pdf_report(analysis):

    filename = "Resume_Report.pdf"

    styles = getSampleStyleSheet()

    doc = SimpleDocTemplate(filename)

    story = []

    story.append(
        Paragraph(
            "AI Career Copilot Report",
            styles["Title"]
        )
    )

    story.append(
        Paragraph(
            f"<b>Resume Score:</b> {analysis['resume_score']}",
            styles["Normal"]
        )
    )

    story.append(
        Paragraph(
            "<br/><b>Professional Summary</b>",
            styles["Heading2"]
        )
    )

    story.append(
        Paragraph(
            analysis["professional_summary"],
            styles["Normal"]
        )
    )

    story.append(
        Paragraph(
            "<br/><b>Strengths</b>",
            styles["Heading2"]
        )
    )

    for s in analysis["strengths"]:

        story.append(
            Paragraph(
                "• " + s,
                styles["Normal"]
            )
        )

    story.append(
        Paragraph(
            "<br/><b>Suggestions</b>",
            styles["Heading2"]
        )
    )

    for s in analysis["top_suggestions"]:

        story.append(
            Paragraph(
                "• " + s,
                styles["Normal"]
            )
        )

    doc.build(story)

    return filename