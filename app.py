import json
import streamlit as st

from text_utils import get_resume_text
from matcher import analyze_match
from guardrails import ethical_notice


st.set_page_config(
    page_title="Resume vs Job Description Matcher",
    page_icon="📄",
    layout="wide"
)

st.title("📄 Resume vs Job Description Matcher")

st.markdown("""
Upload a resume and paste a job description to generate a structured,
evidence-based comparison report.

**This tool does NOT:**
- Rank candidates
- Generate a hireability score
- Make hiring recommendations

Protected attributes are intentionally ignored.
""")

st.info(ethical_notice())


# -------------------------
# Resume Upload
# -------------------------

uploaded_resume = st.file_uploader(
    "Upload Resume (PDF or TXT)",
    type=["pdf", "txt"]
)

# -------------------------
# Job Description Input
# -------------------------

job_description = st.text_area(
    "Paste Job Description",
    height=300,
    placeholder="Paste the full job description here..."
)

# -------------------------
# Run Analysis
# -------------------------

if st.button("Analyze Match"):

    if uploaded_resume is None:
        st.error("Please upload a resume.")
        st.stop()

    if not job_description.strip():
        st.error("Please paste a job description.")
        st.stop()

    try:
        with st.spinner("Analyzing..."):

            resume_text = get_resume_text(uploaded_resume)

            results = analyze_match(
                resume_text,
                job_description
            )

        st.success("Analysis Complete")

        # -------------------------
        # Summary
        # -------------------------

        st.subheader("Summary")

        summary = results["summary"]

        col1, col2 = st.columns(2)

        with col1:
            st.metric(
                "Required Requirements Met",
                f"{summary['required_met']} / {summary['required_total']}"
            )

        with col2:
            st.metric(
                "Preferred Requirements Met",
                f"{summary['preferred_met']} / {summary['preferred_total']}"
            )

        # -------------------------
        # Requirements
        # -------------------------

        st.subheader("Requirement Analysis")

        for item in results["requirements"]:

            requirement = item["requirement"]
            status = item["status"]
            confidence = item["confidence"]
            evidence = item["evidence"]
            req_type = item["type"]

            if status == "met":
                icon = "✅"
            elif status == "partial":
                icon = "🟡"
            else:
                icon = "❌"

            with st.expander(
                f"{icon} {requirement}"
            ):

                st.write(f"**Type:** {req_type.title()}")
                st.write(f"**Status:** {status.title()}")
                st.write(f"**Confidence:** {confidence.title()}")

                st.write("**Evidence:**")

                if evidence:
                    for ev in evidence:
                        st.markdown(f"- {ev}")
                else:
                    st.markdown("- No supporting evidence found.")

        # -------------------------
        # Strengths Beyond JD
        # -------------------------

        st.subheader("Strengths Beyond Job Description")

        st.caption(
        "Potential strengths identified from the resume that are not explicitly requested in the job description."
        )

        strengths = results["strengths_beyond_jd"]

        if strengths:
            for strength in strengths:
                st.markdown(f"- {strength}")
        else:
            st.write("No additional strengths identified.")

        # -------------------------
        # JSON Output
        # -------------------------

        st.subheader("Structured JSON Output")

        st.json(results)

        json_string = json.dumps(
            results,
            indent=2
        )

        st.download_button(
            label="Download JSON Report",
            data=json_string,
            file_name="resume_match_report.json",
            mime="application/json"
        )

    except Exception as e:
        st.error(f"Error: {str(e)}")