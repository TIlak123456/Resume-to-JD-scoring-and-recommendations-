"""
Resume Optimizer Agent - Streamlit Application
An interactive AI-powered resume optimization tool.
"""

import streamlit as st
import os
from dotenv import load_dotenv

from utils.resume_parser import parse_resume, extract_sections
from utils.jd_extractor import process_jd_input, extract_jd_requirements
from utils.llm_client import LLMClient
from utils.resume_generator import generate_from_text

# Load environment variables
load_dotenv()

# Page configuration
st.set_page_config(
    page_title="Resume Optimizer Agent",
    page_icon="📄",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: 700;
        color: #1e3a5f;
        text-align: center;
        margin-bottom: 0.5rem;
    }
    .sub-header {
        font-size: 1.1rem;
        color: #666;
        text-align: center;
        margin-bottom: 2rem;
    }
    .score-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 1.5rem;
        border-radius: 10px;
        color: white;
        text-align: center;
        margin: 1rem 0;
    }
    .score-value {
        font-size: 3rem;
        font-weight: 700;
    }
    .recommendation-card {
        background: #f8f9fa;
        padding: 1rem;
        border-radius: 8px;
        border-left: 4px solid #667eea;
        margin: 0.5rem 0;
    }
    .skill-gap {
        background: #fff3cd;
        padding: 0.5rem 1rem;
        border-radius: 5px;
        margin: 0.25rem 0;
    }
    .chat-message {
        padding: 1rem;
        border-radius: 10px;
        margin: 0.5rem 0;
    }
    .user-message {
        background: #e3f2fd;
        margin-left: 2rem;
    }
    .assistant-message {
        background: #f5f5f5;
        margin-right: 2rem;
    }
    .stButton>button {
        width: 100%;
    }
</style>
""", unsafe_allow_html=True)


def initialize_session_state():
    """Initialize session state variables."""
    defaults = {
        "resume_text": None,
        "resume_filename": None,
        "jd_text": None,
        "jd_source": None,
        "analysis_complete": False,
        "fitment_score": None,
        "recommendations": None,
        "learning_resources": None,
        "chat_history": [],
        "llm_client": None,
        "current_step": "upload",  # upload, jd_input, analysis, recommendations, optimize
        "selected_recommendations": [],
        "optimized_resume": None,
        "connection_tested": False
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


def get_llm_client():
    """Get or create LLM client."""
    if st.session_state.llm_client is None:
        api_key = st.session_state.get("nvidia_api_key") or os.getenv("NVIDIA_API_KEY")
        model = st.session_state.get("nvidia_model") or os.getenv("NVIDIA_MODEL", "meta/llama-3.3-70b-instruct")
        
        if api_key:
            try:
                st.session_state.llm_client = LLMClient(api_key=api_key, model=model)
            except Exception as e:
                st.error(f"Failed to initialize LLM client: {e}")
                return None
    return st.session_state.llm_client


def test_api_connection():
    """Test API connection and return status."""
    llm = get_llm_client()
    if llm is None:
        return False, "LLM client not initialized. Please check your API key."
    return llm.test_connection()


def render_sidebar():
    """Render the sidebar with configuration and navigation."""
    with st.sidebar:
        st.markdown("## ⚙️ Configuration")
        
        # API Key input
        api_key = st.text_input(
            "NVIDIA API Key",
            type="password",
            value=st.session_state.get("nvidia_api_key", os.getenv("NVIDIA_API_KEY", "")),
            help="Enter your NVIDIA NIM API key"
        )
        if api_key:
            st.session_state.nvidia_api_key = api_key
        
        # Model selection
        model_options = [
            "meta/llama-3.3-70b-instruct",
            "meta/llama-3.1-405b-instruct",
            "mistralai/mixtral-8x22b-instruct-v0.1",
            "google/gemma-2-27b-it"
        ]
        selected_model = st.selectbox(
            "Select Model",
            model_options,
            index=0,
            help="Choose the NVIDIA NIM model to use"
        )
        st.session_state.nvidia_model = selected_model
        
        # Reset LLM client if model changed
        if st.session_state.llm_client and st.session_state.llm_client.model != selected_model:
            st.session_state.llm_client = None
            st.session_state.connection_tested = False
        
        # Connection test button
        if api_key:
            if st.button("🔌 Test Connection", use_container_width=True):
                with st.spinner("Testing connection..."):
                    success, message = test_api_connection()
                    if success:
                        st.success(f"✅ {message}")
                        st.session_state.connection_tested = True
                    else:
                        st.error(f"❌ {message}")
                        st.session_state.connection_tested = False
            
            # Show connection status
            if st.session_state.get("connection_tested"):
                st.caption("🟢 API Connected")
            else:
                st.caption("🟡 Connection not tested")
        
        st.divider()
        
        # Progress indicator
        st.markdown("## 📍 Progress")
        steps = {
            "upload": "1. Upload Resume",
            "jd_input": "2. Add Job Description",
            "analysis": "3. Analysis & Scoring",
            "recommendations": "4. Review Recommendations",
            "optimize": "5. Generate Optimized Resume"
        }
        
        current = st.session_state.current_step
        for step_key, step_name in steps.items():
            if step_key == current:
                st.markdown(f"**→ {step_name}**")
            elif list(steps.keys()).index(step_key) < list(steps.keys()).index(current):
                st.markdown(f"✅ {step_name}")
            else:
                st.markdown(f"○ {step_name}")
        
        st.divider()
        
        # Reset button
        if st.button("🔄 Start Over", use_container_width=True):
            for key in list(st.session_state.keys()):
                del st.session_state[key]
            st.rerun()
        
        # Chat history toggle
        st.markdown("## 💬 Chat History")
        if st.session_state.chat_history:
            if st.button("Clear Chat History"):
                st.session_state.chat_history = []
                if st.session_state.llm_client:
                    st.session_state.llm_client.clear_history()
                st.rerun()


def render_upload_step():
    """Render the resume upload step."""
    st.markdown('<p class="main-header">📄 Resume Optimizer Agent</p>', unsafe_allow_html=True)
    st.markdown('<p class="sub-header">Upload your resume and let AI help you optimize it for your dream job</p>', unsafe_allow_html=True)
    
    col1, col2, col3 = st.columns([1, 2, 1])
    
    with col2:
        st.markdown("### Step 1: Upload Your Resume")
        
        uploaded_file = st.file_uploader(
            "Choose your resume file",
            type=["pdf", "docx", "doc"],
            help="Supported formats: PDF, DOCX, DOC"
        )
        
        if uploaded_file:
            with st.spinner("Parsing resume..."):
                file_content = uploaded_file.read()
                result = parse_resume(file_content, uploaded_file.name)
                
                if result["success"]:
                    st.session_state.resume_text = result["text"]
                    st.session_state.resume_filename = result["filename"]
                    st.success(f"✅ Successfully parsed: {uploaded_file.name}")
                    
                    with st.expander("Preview extracted text", expanded=False):
                        st.text_area(
                            "Resume Content",
                            result["text"][:3000] + ("..." if len(result["text"]) > 3000 else ""),
                            height=300,
                            disabled=True
                        )
                    
                    if st.button("Continue to Job Description →", type="primary", use_container_width=True):
                        st.session_state.current_step = "jd_input"
                        st.rerun()
                else:
                    st.error(f"❌ Error: {result['error']}")


def render_jd_input_step():
    """Render the job description input step."""
    st.markdown("### Step 2: Add Job Description")
    
    st.info("You can provide the job description in multiple ways:")
    
    input_method = st.radio(
        "Choose input method:",
        ["Paste URL (LinkedIn, Career Site, etc.)", "Paste Job Description Text"],
        horizontal=True
    )
    
    if input_method == "Paste URL (LinkedIn, Career Site, etc.)":
        url_input = st.text_input(
            "Enter job posting URL",
            placeholder="https://www.linkedin.com/jobs/view/..."
        )
        
        if url_input and st.button("Extract Job Description", type="primary"):
            with st.spinner("Extracting job description from URL..."):
                result = process_jd_input(url_input)
                
                if result["success"]:
                    st.session_state.jd_text = result["description"]
                    st.session_state.jd_source = f"URL: {url_input}"
                    st.success("✅ Successfully extracted job description!")
                    
                    with st.expander("Preview extracted JD", expanded=True):
                        st.text_area("Job Description", result["description"][:2000], height=200, disabled=True)
                    
                elif result.get("requires_manual_input"):
                    st.warning(f"⚠️ {result['error']}")
                    st.markdown("Please paste the job description manually below:")
                    
                    manual_jd = st.text_area(
                        "Paste Job Description",
                        height=300,
                        placeholder="Copy and paste the full job description here..."
                    )
                    
                    if manual_jd and st.button("Use This Job Description"):
                        st.session_state.jd_text = manual_jd
                        st.session_state.jd_source = "Manual input (URL fallback)"
                        st.rerun()
                else:
                    st.error(f"❌ {result['error']}")
    
    else:  # Paste text directly
        jd_text = st.text_area(
            "Paste the full job description",
            height=300,
            placeholder="Copy and paste the complete job description here including requirements, responsibilities, and qualifications..."
        )
        
        if jd_text:
            st.session_state.jd_text = jd_text
            st.session_state.jd_source = "Manual input"
    
    # Navigation buttons
    col1, col2 = st.columns(2)
    
    with col1:
        if st.button("← Back to Upload"):
            st.session_state.current_step = "upload"
            st.rerun()
    
    with col2:
        if st.session_state.jd_text:
            if st.button("Analyze Fitment →", type="primary"):
                st.session_state.current_step = "analysis"
                st.rerun()


def render_analysis_step():
    """Render the analysis and scoring step."""
    st.markdown("### Step 3: Resume Analysis & Fitment Score")
    
    llm = get_llm_client()
    
    if not llm:
        st.error("Please configure your NVIDIA API key in the sidebar.")
        return
    
    # Test connection first if not already tested
    if not st.session_state.get("connection_tested"):
        with st.spinner("🔌 Testing API connection..."):
            success, message = llm.test_connection()
            if not success:
                st.error(f"❌ {message}")
                st.info("💡 Please check your API key and internet connection, then click 'Test Connection' in the sidebar.")
                if st.button("← Back to JD Input"):
                    st.session_state.current_step = "jd_input"
                    st.rerun()
                return
            else:
                st.session_state.connection_tested = True
    
    # Run analysis
    if not st.session_state.analysis_complete:
        with st.spinner("🔍 Analyzing your resume and job description..."):
            try:
                # Calculate fitment score
                fitment_analysis = llm.calculate_fitment_score(
                    st.session_state.resume_text,
                    st.session_state.jd_text
                )
                st.session_state.fitment_score = fitment_analysis
                
                # Store in chat history
                st.session_state.chat_history.append({
                    "role": "assistant",
                    "content": fitment_analysis,
                    "type": "analysis"
                })
                
                st.session_state.analysis_complete = True
                st.rerun()
                
            except Exception as e:
                error_msg = str(e)
                if "connect" in error_msg.lower() or "timeout" in error_msg.lower():
                    st.error("❌ Connection error: Unable to reach NVIDIA API.")
                    st.info("💡 Please check your internet connection and try again.")
                elif "401" in error_msg or "unauthorized" in error_msg.lower():
                    st.error("❌ Authentication failed: Invalid API key.")
                elif "429" in error_msg:
                    st.error("❌ Rate limit exceeded. Please wait a moment and try again.")
                else:
                    st.error(f"❌ Analysis failed: {error_msg}")
                
                st.session_state.connection_tested = False
                
                if st.button("🔄 Retry Analysis"):
                    st.rerun()
                return
    
    # Display analysis results
    if st.session_state.fitment_score:
        st.markdown("#### 📊 Fitment Analysis")
        st.markdown(st.session_state.fitment_score)
        
        st.divider()
        
        # Interactive chat for follow-up questions
        st.markdown("#### 💬 Ask Follow-up Questions")
        
        user_question = st.text_input(
            "Ask about the analysis...",
            placeholder="e.g., 'What specific skills am I missing?' or 'How can I highlight my experience better?'"
        )
        
        if user_question and st.button("Ask", type="secondary"):
            with st.spinner("Thinking..."):
                response = llm.chat(user_question)
                st.session_state.chat_history.append({"role": "user", "content": user_question})
                st.session_state.chat_history.append({"role": "assistant", "content": response})
                st.rerun()
        
        # Show recent chat
        if len(st.session_state.chat_history) > 1:
            with st.expander("Recent Conversation", expanded=True):
                for msg in st.session_state.chat_history[-6:]:
                    if msg["role"] == "user":
                        st.markdown(f"**You:** {msg['content']}")
                    else:
                        if msg.get("type") != "analysis":
                            st.markdown(f"**Agent:** {msg['content']}")
    
    # Navigation
    col1, col2 = st.columns(2)
    
    with col1:
        if st.button("← Back to JD Input"):
            st.session_state.current_step = "jd_input"
            st.session_state.analysis_complete = False
            st.rerun()
    
    with col2:
        if st.button("Get Recommendations →", type="primary"):
            st.session_state.current_step = "recommendations"
            st.rerun()


def render_recommendations_step():
    """Render the recommendations step."""
    st.markdown("### Step 4: Optimization Recommendations")
    
    llm = get_llm_client()
    
    if not llm:
        st.error("Please configure your NVIDIA API key in the sidebar.")
        return
    
    # Get recommendations if not already done
    if not st.session_state.recommendations:
        with st.spinner("🎯 Generating personalized recommendations..."):
            try:
                recommendations = llm.get_optimization_recommendations(
                    st.session_state.resume_text,
                    st.session_state.jd_text,
                    st.session_state.fitment_score or ""
                )
                st.session_state.recommendations = recommendations
                
                # Also get learning resources
                learning = llm.get_learning_recommendations(
                    f"Based on the job requirements and resume analysis: {st.session_state.fitment_score}"
                )
                st.session_state.learning_resources = learning
                
            except Exception as e:
                st.error(f"Failed to generate recommendations: {str(e)}")
                return
    
    # Display recommendations
    tab1, tab2 = st.tabs(["📝 Resume Recommendations", "📚 Learning Resources"])
    
    with tab1:
        st.markdown("#### Recommended Optimizations")
        st.markdown(st.session_state.recommendations)
        
        st.divider()
        
        # Selection for which recommendations to apply
        st.markdown("#### Select Recommendations to Apply")
        
        apply_all = st.checkbox("Apply all recommendations", value=True)
        
        custom_instructions = st.text_area(
            "Additional instructions (optional)",
            placeholder="e.g., 'Focus more on leadership experience' or 'Keep the resume to one page'"
        )
        
        st.session_state.custom_instructions = custom_instructions
        st.session_state.apply_all = apply_all
    
    with tab2:
        st.markdown("#### 📚 Recommended Learning Resources")
        st.markdown(st.session_state.learning_resources)
    
    # Interactive refinement
    st.divider()
    st.markdown("#### 💬 Refine Recommendations")
    
    refinement_input = st.text_input(
        "Ask for specific changes or clarifications...",
        placeholder="e.g., 'Can you suggest stronger action verbs for my experience section?'"
    )
    
    if refinement_input and st.button("Get Refined Suggestions"):
        with st.spinner("Refining..."):
            response = llm.chat(refinement_input)
            st.session_state.chat_history.append({"role": "user", "content": refinement_input})
            st.session_state.chat_history.append({"role": "assistant", "content": response})
            st.markdown("**Agent Response:**")
            st.markdown(response)
    
    # Navigation
    col1, col2 = st.columns(2)
    
    with col1:
        if st.button("← Back to Analysis"):
            st.session_state.current_step = "analysis"
            st.rerun()
    
    with col2:
        if st.button("Generate Optimized Resume →", type="primary"):
            st.session_state.current_step = "optimize"
            st.rerun()


def render_optimize_step():
    """Render the final optimization and download step."""
    st.markdown("### Step 5: Generate Optimized Resume")
    
    llm = get_llm_client()
    
    if not llm:
        st.error("Please configure your NVIDIA API key in the sidebar.")
        return
    
    # Generate optimized resume
    if not st.session_state.optimized_resume:
        with st.spinner("✨ Generating your optimized resume..."):
            try:
                # Build optimization prompt
                instructions = st.session_state.get("custom_instructions", "")
                
                prompt = f"""Based on all our previous analysis and recommendations, generate a complete optimized version of the resume.

Original Resume:
---
{st.session_state.resume_text}
---

Job Description:
---
{st.session_state.jd_text}
---

Recommendations to apply:
{st.session_state.recommendations}

{f"Additional Instructions: {instructions}" if instructions else ""}

Generate the complete optimized resume text. Maintain the original structure but incorporate all the recommended improvements. Make sure to:
1. Incorporate relevant keywords from the JD
2. Use strong action verbs
3. Quantify achievements where possible
4. Optimize for ATS compatibility
5. Keep it professional and truthful

Output the complete resume text, ready to be formatted."""

                optimized = llm.chat(prompt)
                st.session_state.optimized_resume = optimized
                
            except Exception as e:
                st.error(f"Failed to generate optimized resume: {str(e)}")
                return
    
    # Display optimized resume
    st.markdown("#### ✅ Your Optimized Resume")
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        optimized_text = st.text_area(
            "Review and edit if needed:",
            st.session_state.optimized_resume,
            height=500
        )
        st.session_state.optimized_resume = optimized_text
    
    with col2:
        st.markdown("#### 📥 Download Options")
        
        # Generate downloadable files
        try:
            docx_bytes = generate_from_text(optimized_text, "docx")
            pdf_bytes = generate_from_text(optimized_text, "pdf")
            
            st.download_button(
                label="📄 Download as DOCX",
                data=docx_bytes,
                file_name="optimized_resume.docx",
                mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                use_container_width=True
            )
            
            st.download_button(
                label="📑 Download as PDF",
                data=pdf_bytes,
                file_name="optimized_resume.pdf",
                mime="application/pdf",
                use_container_width=True
            )
            
        except Exception as e:
            st.error(f"Error generating files: {str(e)}")
        
        st.divider()
        
        st.markdown("#### 🔄 Need Changes?")
        
        change_request = st.text_area(
            "Describe what you'd like to change:",
            placeholder="e.g., 'Make the summary more concise' or 'Add more emphasis on Python skills'"
        )
        
        if change_request and st.button("Apply Changes"):
            with st.spinner("Applying changes..."):
                prompt = f"""Modify the following resume based on this request: {change_request}

Current Resume:
---
{st.session_state.optimized_resume}
---

Apply the requested changes and output the complete updated resume."""
                
                updated = llm.chat(prompt)
                st.session_state.optimized_resume = updated
                st.rerun()
    
    # Final chat interface
    st.divider()
    st.markdown("#### 💬 Continue the Conversation")
    
    final_input = st.text_input(
        "Any other questions or requests?",
        placeholder="e.g., 'How should I prepare for the interview?' or 'What else can I do to stand out?'"
    )
    
    if final_input and st.button("Ask Agent"):
        with st.spinner("Thinking..."):
            response = llm.chat(final_input)
            st.session_state.chat_history.append({"role": "user", "content": final_input})
            st.session_state.chat_history.append({"role": "assistant", "content": response})
            st.markdown("**Agent:**")
            st.markdown(response)
    
    # Navigation
    if st.button("← Back to Recommendations"):
        st.session_state.current_step = "recommendations"
        st.session_state.optimized_resume = None
        st.rerun()


def main():
    """Main application entry point."""
    initialize_session_state()
    render_sidebar()
    
    # Check for API key
    if not st.session_state.get("nvidia_api_key") and not os.getenv("NVIDIA_API_KEY"):
        st.warning("⚠️ Please enter your NVIDIA API key in the sidebar to get started.")
    
    # Render current step
    step_renderers = {
        "upload": render_upload_step,
        "jd_input": render_jd_input_step,
        "analysis": render_analysis_step,
        "recommendations": render_recommendations_step,
        "optimize": render_optimize_step
    }
    
    current_step = st.session_state.current_step
    renderer = step_renderers.get(current_step, render_upload_step)
    renderer()


if __name__ == "__main__":
    main()
