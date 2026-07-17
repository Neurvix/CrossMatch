import os
import streamlit as st
from pypdf import PdfReader
from dotenv import load_dotenv
import google.genai as genai

# Load environment variables
load_dotenv()

# Initialize the modern Gemini Client
client = genai.Client()

def extract_text_from_pdf(uploaded_file):
    """Helper function to extract text from an uploaded PDF file."""
    reader = PdfReader(uploaded_file)
    text = ""
    for page in reader.pages:
        page_text = page.extract_text()
        if page_text:
            text += page_text + "\n"
    return text

# --- Streamlit UI Setup ---
st.set_page_config(page_title="CrossMatch AI", layout="centered")
st.title("🎯 CrossMatch AI")
st.subheader("Resume Gap & Skill Matcher")

# User Inputs
uploaded_file = st.file_uploader("Upload your Resume (PDF format)", type=["pdf"])
job_description = st.text_area("Paste the Job Description Here", height=200)

if st.button("Analyze Application"):
    if not uploaded_file or not job_description:
        st.error("Please provide both a resume PDF and a job description!")
    else:
        with st.spinner("CrossMatch AI is analyzing your profile..."):
            # 1. Extract text from the uploaded PDF resume
            resume_text = extract_text_from_pdf(uploaded_file)
            
            # 2. Construct the prompt for Gemini
            prompt = f"""
            You are an expert HR Manager and Technical Recruiter. 
            Analyze the provided Resume against the Job Description.

            Tasks to perform:
            1. **Missing Skills Match**: Identify critical hard skills, tools, methodologies, or soft skills present in the Job Description but completely missing or weak in the Resume. 
            2. **Work Experience Gaps**: Chronologically audit the work experience history in the resume. Identify and explicitly point out any noticeable gaps between employment dates (e.g., gaps of several months or years). If no gaps exist, state that clearly.

            Provide your response in clear, professional Markdown format with separate headers for "Missing Requirements & Skills" and "Employment History Gap Analysis".

            ---
            JOB DESCRIPTION:
            {job_description}

            ---
            RESUME TEXT:
            {resume_text}
            """
            
            try:
                # 3. Request analysis using the modern active gemini-3.5-flash model
                response = client.models.generate_content(
                    model='gemini-3.5-flash',
                    contents=prompt,
                )
                
                # 4. Display results to the user
                st.success("Analysis Complete!")
                st.markdown(response.text)
                
            except Exception as e:
                st.error(f"An error occurred during analysis: {e}")