import streamlit as st
import plotly.graph_objects as go

from utils import (
    extract_text_from_pdf,
    analyze_resume,
    job_match,
    improve_resume,
    generate_interview_questions,
    generate_roadmap,
    generate_cover_letter,
    chat_with_resume,
    generate_pdf_report
)

# -------------------------------------------------------
# Page Configuration
# -------------------------------------------------------

st.set_page_config(
    page_title="AI Career Copilot",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

# -------------------------------------------------------
# Session State
# -------------------------------------------------------

if "resume_text" not in st.session_state:
    st.session_state.resume_text = ""

if "job_description" not in st.session_state:
    st.session_state.job_description = ""

if "resume_analysis" not in st.session_state:
    st.session_state.resume_analysis = None

if "job_match" not in st.session_state:
    st.session_state.job_match = None

# -------------------------------------------------------
# Sidebar
# -------------------------------------------------------

with st.sidebar:

    st.title("🤖 AI Career Copilot")

    st.caption("Powered by Gemini 2.5 Flash")

    st.divider()

    resume_file = st.file_uploader(
        "📄 Upload Resume",
        type=["pdf"]
    )

    job_file = st.file_uploader(
        "💼 Upload Job Description",
        type=["pdf", "txt"]
    )

    st.divider()

    model_name = st.selectbox(
        "AI Model",
        [
            "Gemini 2.5 Flash"
        ]
    )

    st.divider()

    analyze = st.button(
        "🚀 Analyze Resume",
        use_container_width=True
    )

# -------------------------------------------------------
# Header
# -------------------------------------------------------

st.title("🤖 AI Career Copilot")

st.markdown(
"""
Analyze resumes, compare with job descriptions,
improve your CV, prepare for interviews and generate
career guidance using Gemini AI.
"""
)

st.divider()

# -------------------------------------------------------
# Analyze Button
# -------------------------------------------------------

if analyze:

    if resume_file is None:

        st.error("Please upload your resume.")

    else:

        with st.spinner("Reading Resume..."):

            st.session_state.resume_text = extract_text_from_pdf(
                resume_file
            )

        with st.spinner("Analyzing Resume..."):

            st.session_state.resume_analysis = analyze_resume(
                st.session_state.resume_text
            )

        if job_file is not None:

            if job_file.name.endswith(".pdf"):

                st.session_state.job_description = extract_text_from_pdf(
                    job_file
                )

            else:

                st.session_state.job_description = (
                    job_file.read()
                    .decode("utf-8")
                )

            with st.spinner("Matching Resume..."):

                st.session_state.job_match = job_match(
                    st.session_state.resume_text,
                    st.session_state.job_description
                )

        st.success("Analysis Completed Successfully!")

# -------------------------------------------------------
# Dashboard
# -------------------------------------------------------

col1, col2, col3, col4 = st.columns(4)

resume_score = "--"
job_score = "--"
skills = "--"
missing = "--"

if st.session_state.resume_analysis:

    resume_score = (
        st.session_state.resume_analysis["resume_score"]
    )

    skills = len(
        st.session_state.resume_analysis["technical_skills"]
    )

    missing = len(
        st.session_state.resume_analysis["missing_sections"]
    )


if st.session_state.job_match:

    job_score = (
        st.session_state.job_match["job_match_score"]
    )

col1.metric(
    "Resume Score",
    resume_score
)

col2.metric(
    "Job Match",
    job_score
)

col3.metric(
    "Technical Skills",
    skills
)

col4.metric(
    "Missing Sections",
    missing
)

st.divider()
# -------------------------------------------------------
# Resume Score Gauge
# -------------------------------------------------------

if st.session_state.resume_analysis:

    fig = go.Figure(go.Indicator(

        mode="gauge+number",

        value=st.session_state.resume_analysis["resume_score"],

        title={"text": "AI Resume Score"},

        gauge={

            "axis": {"range": [0, 100]},

            "bar": {"color": "#00C853"},

            "steps": [

                {"range": [0, 40], "color": "#ffb3b3"},

                {"range": [40, 70], "color": "#ffe699"},

                {"range": [70, 100], "color": "#b6fcb6"}

            ]

        }

    ))

    st.plotly_chart(
        fig,
        use_container_width=True
    )

st.divider()

# -------------------------------------------------------
# Tabs
# -------------------------------------------------------

tab1, tab2, tab3, tab4, tab5, tab6, tab7 = st.tabs(
    [
        "📄 Resume Analysis",
        "🎯 Job Match",
        "✨ Resume Improvement",
        "🎤 Interview Questions",
        "🗺 Career Roadmap",
        "✉ Cover Letter",
        "💬 AI Chat"
    ]
)

# ============================================================
# Resume Analysis
# ============================================================

with tab1:

    st.subheader("📄 Resume Analysis")

    if st.session_state.resume_analysis is None:

        st.info("Upload your resume and click 'Analyze Resume'.")

    else:

        analysis = st.session_state.resume_analysis

        st.metric(
            "Resume Score",
            f"{analysis['resume_score']}/100"
        )

        st.divider()

        st.markdown("### 👤 Professional Summary")

        st.success(
            analysis["professional_summary"]
        )

        st.divider()

        col1, col2 = st.columns(2)

        with col1:

            st.markdown("### 💪 Strengths")

            for item in analysis["strengths"]:

                st.success(item)

        with col2:

            st.markdown("### ⚠ Weaknesses")

            for item in analysis["weaknesses"]:

                st.error(item)

        st.divider()

        col1, col2 = st.columns(2)

        with col1:

            st.markdown("### 💻 Technical Skills")

            for skill in analysis["technical_skills"]:

                st.info(skill)

        with col2:

            st.markdown("### 🤝 Soft Skills")

            for skill in analysis["soft_skills"]:

                st.info(skill)

        st.divider()

        st.markdown("### 📂 Projects Evaluation")

        st.metric(
            "Project Rating",
            f"{analysis['projects_evaluation']['rating']}/10"
        )

        st.write(
            analysis["projects_evaluation"]["feedback"]
        )

        st.divider()

        st.markdown("### ❌ Missing Sections")

        if len(analysis["missing_sections"]) == 0:

            st.success("No major sections are missing.")

        else:

            for item in analysis["missing_sections"]:

                st.warning(item)

                st.divider()

        st.markdown("### 🚀 Top Suggestions")

        for item in analysis["top_suggestions"]:

            st.write(f"✅ {item}")

        # ============================================================
        # Download AI Report
        # ============================================================

        st.divider()

        pdf = generate_pdf_report(analysis)

        with open(pdf, "rb") as file:

            st.download_button(

                label="📥 Download AI Report",

                data=file,

                file_name="AI_Resume_Report.pdf",

                mime="application/pdf",

                use_container_width=True

            )
# ============================================================
# Job Match
# ============================================================

with tab2:

    st.subheader("🎯 Job Match Analysis")

    if st.session_state.job_match is None:

        st.info("Upload a Job Description and click Analyze Resume.")

    else:

        match = st.session_state.job_match

        c1, c2 = st.columns(2)

        with c1:

            st.metric(
                "Job Match",
                f"{match['job_match_score']}%"
            )

        with c2:

            st.metric(
                "Keyword Match",
                f"{match['keyword_match_percentage']}%"
            )

        st.divider()

        col1, col2 = st.columns(2)

        with col1:

            st.markdown("### ✅ Matching Skills")

            for skill in match["matching_skills"]:

                st.success(skill)

        with col2:

            st.markdown("### ❌ Missing Skills")

            for skill in match["missing_skills"]:

                st.error(skill)

        st.divider()

        st.markdown("### 💼 Experience Match")

        st.write(
            match["experience_match"]
        )

        st.divider()

        st.markdown("### 📂 Project Match")

        st.write(
            match["project_match"]
        )

        st.divider()

        st.markdown("### ⭐ Recommendation")

        st.success(
            match["recommendation"]
        )

# ============================================================
# Resume Improvement
# ============================================================

with tab3:

    st.subheader("✨ Resume Improvement")

    if st.session_state.resume_text == "":

        st.info("Upload a resume first.")

    else:

        if st.button(
            "Generate Improved Resume"
        ):

            with st.spinner(
                "Improving Resume..."
            ):

                improved = improve_resume(
                    st.session_state.resume_text
                )

            st.markdown(improved)
# ============================================================
# Interview Questions
# ============================================================

with tab4:

    st.subheader("🎤 AI Interview Preparation")

    if st.session_state.resume_text == "":

        st.info("Upload a resume first.")

    else:

        if st.button(
            "Generate Interview Questions",
            use_container_width=True
        ):

            with st.spinner("Generating Questions..."):

                interview = generate_interview_questions(
                    st.session_state.resume_text
                )

            st.markdown(interview)


# ============================================================
# Career Roadmap
# ============================================================

with tab5:

    st.subheader("🗺 AI Career Roadmap")

    if st.session_state.resume_text == "":

        st.info("Upload a resume first.")

    else:

        career = st.selectbox(

            "Choose Your Career Goal",

            [
                "AI Engineer",
                "Machine Learning Engineer",
                "Data Scientist",
                "Data Analyst",
                "Software Engineer",
                "Backend Developer",
                "Full Stack Developer",
                "Cloud Engineer"
            ]
        )

        if st.button(
            "Generate Roadmap",
            use_container_width=True
        ):

            with st.spinner("Creating Career Roadmap..."):

                roadmap = generate_roadmap(
                    st.session_state.resume_text,
                    career
                )

            st.markdown(roadmap)


# ============================================================
# Cover Letter
# ============================================================

with tab6:

    st.subheader("✉ AI Cover Letter")

    if st.session_state.resume_text == "":

        st.info("Upload your resume first.")

    elif st.session_state.job_description == "":

        st.warning("Upload Job Description.")

    else:

        if st.button(
            "Generate Cover Letter",
            use_container_width=True
        ):

            with st.spinner("Writing Cover Letter..."):

                cover = generate_cover_letter(
                    st.session_state.resume_text,
                    st.session_state.job_description
                )

            st.markdown(cover)


# ============================================================
# AI Resume Chat
# ============================================================

with tab7:

    st.subheader("💬 Chat with your Resume")

    if st.session_state.resume_text == "":

        st.info("Upload your resume first.")

    else:

        question = st.text_input(
            "Ask anything about your resume"
        )

        if st.button(
            "Ask AI",
            use_container_width=True
        ):

            if question.strip() == "":

                st.warning("Please enter a question.")

            else:

                with st.spinner("Thinking..."):

                    answer = chat_with_resume(
                        st.session_state.resume_text,
                        question
                    )

                st.markdown(answer)