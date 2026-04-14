"""Streamlit web interface for the Resume Analyzer Chatbot."""

import streamlit as st
import tempfile
from pathlib import Path
from resume_analyzer import ResumeParser, ResumeAnalyzer
from hf_agent import HFResumeAgent


def initialize_session_state():
    """Initialize Streamlit session state."""
    if "agent" not in st.session_state:
        st.session_state.agent = None
    if "agent_loaded" not in st.session_state:
        st.session_state.agent_loaded = False
    if "resume_loaded" not in st.session_state:
        st.session_state.resume_loaded = False
    if "resume_text" not in st.session_state:
        st.session_state.resume_text = None
    if "chat_messages" not in st.session_state:
        st.session_state.chat_messages = []


def load_agent():
    """Load the HF agent with status indicator."""
    if not st.session_state.agent_loaded:
        # Check for the secret before trying to load
        if "HUGGINGFACE_API_TOKEN" not in st.secrets:
            st.error("🚨 Hugging Face API token not found! Please add it to your Streamlit secrets.")
            st.stop()
            
        with st.spinner("🤖 Initializing AI agent..."):
            try:
                st.session_state.agent = HFResumeAgent(api_token=st.secrets["HUGGINGFACE_API_TOKEN"])
                st.session_state.agent_loaded = True
                st.success("✅ AI agent initialized successfully!")
            except Exception as e:
                st.error(f"🔥 Failed to initialize AI agent: {e}")
                st.stop()


def main():
    """Main Streamlit app."""
    st.set_page_config(
        page_title="Resume Analyzer Chatbot",
        page_icon="📄",
        layout="wide",
        initial_sidebar_state="expanded",
    )

    # Custom CSS
    st.markdown(
        """
    <style>
    .main {
        padding: 2rem;
    }
    .stTabs [data-baseweb="tab-list"] {
        gap: 2rem;
    }
    </style>
    """,
        unsafe_allow_html=True,
    )

    initialize_session_state()
    
    # Show title and description first
    st.title("📄 Resume Analyzer & Career Chatbot")
    st.markdown("Powered by open-source Falcon LLM - No API keys required!")
    
    # Load agent if not loaded
    load_agent()

    # Sidebar
    with st.sidebar:
        st.title("🚀 Resume Analyzer")
        st.markdown("---")

        # Resume upload
        st.subheader("📤 Upload Resume")
        uploaded_file = st.file_uploader(
            "Choose a resume file (PDF, DOCX, or TXT)", type=["pdf", "docx", "txt"]
        )

        if uploaded_file is not None:
            if not st.session_state.agent_loaded:
                st.error("⚠️ AI model is still loading. Please wait...")
            else:
                with tempfile.TemporaryDirectory() as tmpdir:
                    file_path = Path(tmpdir) / uploaded_file.name
                    file_path.write_bytes(uploaded_file.getbuffer())

                    try:
                        resume_text = ResumeParser.parse_resume(str(file_path))
                        st.session_state.resume_text = resume_text
                        st.session_state.resume_loaded = True
                        st.session_state.agent.set_resume_context(resume_text)

                        st.success("✓ Resume loaded successfully!")

                        # Display summary
                        with st.expander("📊 Resume Summary"):
                            summary = ResumeAnalyzer.get_resume_summary(resume_text)
                            col1, col2 = st.columns(2)
                            with col1:
                                st.write(f"📧 **Email:** {summary['email'] or 'Not found'}")
                                st.write(f"📱 **Phone:** {summary['phone'] or 'Not found'}")
                            with col2:
                                st.write(f"🔧 **Skills Found:** {len(summary['skills'])}")
                                if summary['skills']:
                                    st.write(f"**Sample:** {', '.join(summary['skills'][:5])}")

                    except Exception as e:
                        st.error(f"Error loading resume: {str(e)}")

        st.markdown("---")

        if st.session_state.resume_loaded:
            st.success("✓ Resume Loaded")
            if st.button("🔄 Clear Resume & Chat History"):
                st.session_state.resume_loaded = False
                st.session_state.resume_text = None
                st.session_state.chat_messages = []
                st.session_state.agent.clear_history()
                st.rerun()
        else:
            st.info("No resume loaded yet. Upload one to get started!")

    # Main content
    st.title("📄 LLM-based Smart Resume Analyzer & Chatbot")
    st.markdown("Powered by Open-source Hugging Face LLM")

    if not st.session_state.agent_loaded:
        st.warning("⏳ Loading AI model... This may take 1-2 minutes on first run.")
        st.info("The model will be cached for faster loading on subsequent runs.")
        
    elif not st.session_state.resume_loaded:
        st.info("👈 Please upload a resume in the sidebar to get started!")
        st.markdown(
            """
        ### Features:
        - 🔍 Resume Analysis
        - 💼 Job Matching
        - 🎯 Job Role Suggestions
        - 🤝 Interview Preparation
        - 💬 Resume Q&A Chat
        """
        )
    else:
        # Tabs - only show when agent is loaded AND resume is loaded
        if st.session_state.agent_loaded and st.session_state.resume_loaded:
            tab1, tab2, tab3, tab4, tab5 = st.tabs(
                [
                    "💬 Chat",
                    "🔍 Analysis",
                    "💼 Job Matching",
                    "🎯 Job Suggestions",
                    "🤝 Interview Prep",
                ]
            )

            with tab1:
                st.subheader("Resume Q&A Chat")
                st.markdown("Ask questions about the resume or get advice.")

                # Chat display
                for message in st.session_state.chat_messages:
                    with st.chat_message(message["role"]):
                        st.write(message["content"])

                # Chat input
                if prompt := st.chat_input("Ask a question about the resume..."):
                    st.session_state.chat_messages.append({"role": "user", "content": prompt})

                    with st.chat_message("user"):
                        st.write(prompt)

                    with st.chat_message("assistant"):
                        with st.spinner("Thinking..."):
                            try:
                                response = st.session_state.agent.chat(prompt)
                                st.write(response)
                                st.session_state.chat_messages.append(
                                    {"role": "assistant", "content": response}
                                )
                            except Exception as e:
                                st.error(f"Error: {str(e)}")

            with tab2:
                st.subheader("Resume Analysis & Feedback")

                if st.button("🔄 Generate Analysis"):
                    with st.spinner("Analyzing resume..."):
                        try:
                            feedback = st.session_state.agent.analyze_resume()
                            st.markdown(feedback)
                        except Exception as e:
                            st.error(f"Error: {str(e)}")

            with tab3:
                st.subheader("Job Description Matching")

                job_description = st.text_area(
                    "Paste the job description here:",
                    height=300,
                    placeholder="Enter the job description you want to match against...",
                )

                if st.button("📊 Analyze Match"):
                    if job_description:
                        with st.spinner("Analyzing job match..."):
                            try:
                                analysis = st.session_state.agent.job_match(
                                    job_description
                                )
                                st.markdown(analysis)
                            except Exception as e:
                                st.error(f"Error: {str(e)}")
                    else:
                        st.warning("Please enter a job description first.")

            with tab4:
                st.subheader("Suggested Job Roles")

                target_roles = st.text_input(
                    "Enter target roles/industries (optional):",
                    placeholder="e.g., Data Science, Full Stack Developer, Product Manager",
                )

                if st.button("💼 Get Suggestions"):
                    with st.spinner("Generating suggestions..."):
                        try:
                            suggestions = st.session_state.agent.suggest_roles(
                                target_roles if target_roles else None
                            )
                            st.markdown(suggestions)
                        except Exception as e:
                            st.error(f"Error: {str(e)}")

            with tab5:
                st.subheader("Interview Preparation Tips")

                if st.button("🎯 Get Interview Tips"):
                    with st.spinner("Generating interview tips..."):
                        try:
                            tips = st.session_state.agent.interview_prep()
                            st.markdown(tips)
                        except Exception as e:
                            st.error(f"Error: {str(e)}")


if __name__ == "__main__":
    main()
