# 📄 LLM-based Smart Resume Analyzer & Chatbot

An intelligent resume analysis and job matching chatbot powered by open-source LLMs from Hugging Face. Features both CLI and web interfaces for resume parsing, job matching, and interview preparation. **No API keys or paid services required!**

## ✨ Features

- 🔍 **Resume Analysis** - Get detailed feedback on resume structure, content, and formatting
- 💼 **Job Matching** - Compare resume against job descriptions with match analysis
- 🎯 **Job Role Suggestions** - Get suggested job positions based on resume content
- 🤝 **Interview Preparation** - Get tips and potential questions for interviews
- 💬 **Resume Q&A Chat** - Ask questions about the resume using Claude AI
- 📤 **Multi-Format Support** - Parse PDF, DOCX, and TXT resume files
- 🌐 **Web & CLI Interfaces** - Use via Streamlit web app or command-line

## 📋 Prerequisites

- Python 3.8 or higher
- 4GB+ RAM (8GB+ recommended for Mistral-7B model)
- GPU (optional, but recommended for faster inference)

## 🚀 Installation

### 1. Clone or Download the Project

```bash
cd path/to/your/project
```

### 2. Create a Virtual Environment (Optional but Recommended)

```bash
# On Windows
python -m venv venv
venv\Scripts\activate

# On macOS/Linux
python -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Setup (Optional Environment Configuration)

Create a `.env` file if you want to customize the model (otherwise defaults to TinyLlama):

```bash
# .env (optional - uses defaults if not set)
HF_MODEL_NAME=tiiuae/falcon-rw-1b
USE_QUANTIZATION=False
```

Or copy `.env.example`:
```bash
cp .env.example .env
```

## 🎮 Usage

### Option 1: Web Interface (Streamlit)

```bash
streamlit run app.py
```

This will open a web browser with the interactive interface. You can:
- Upload your resume
- Use the chat interface
- Get job matches
- View interview tips

### Option 2: Command-Line Interface (CLI)

```bash
python cli.py
```

The CLI provides an interactive menu where you can:
- Load a resume (provide full file path)
- Analyze the resume
- Chat with the agent
- Get job role suggestions
- Check job matches
- Get interview tips

**CLI Commands:**
```
1. load     - Load a resume file
2. analyze  - Analyze loaded resume
3. chat     - Chat with the resume agent
4. job      - Analyze resume for a job description
5. suggest  - Get job role suggestions
6. interview - Get interview preparation tips
7. feedback - Get detailed resume feedback
8. clear    - Clear conversation history
9. help     - Show menu
0. exit     - Exit
```

## 💻 Project Structure

```
ml/
├── app.py                  # Streamlit web interface
├── cli.py                  # Command-line interface
├── claude_agent.py         # Claude AI integration
├── resume_analyzer.py      # Resume parsing and analysis
├── config.py              # Configuration settings
├── requirements.txt       # Python dependencies
├── .env                   # Environment variables (create this)
└── README.md              # This file
```

## 📚 Module Descriptions

### `resume_analyzer.py`
Handles resume parsing from multiple file formats (PDF, DOCX, TXT) and extracts key information like email, phone, and skills.

**Key Classes:**
- `ResumeParser` - Parses resumes and extracts contact info
- `ResumeAnalyzer` - Analyzes resume structure and content

### `claude_agent.py`
Manages interactions with Claude AI for resume analysis and job matching.

**Key Class:**
- `ClaudeResumeAgent` - Main agent for conversational resume analysis

### `app.py`
Streamlit-based web interface with tabs for different resume analysis functions.

### `cli.py`
Command-line interface for users who prefer terminal-based interaction.

## 🔄 Example Workflows

### Workflow 1: Analyze Resume and Get Job Suggestions

**Web Interface:**
1. Open http://localhost:8501
2. Upload your resume in the sidebar
3. Click "Get Suggestions" in the Job Suggestions tab

**CLI:**
```
Enter command: load
Enter the path to your resume file: /path/to/resume.pdf
Enter command: suggest
Enter target roles/industries: Data Science, Machine Learning
```

### Workflow 2: Match Resume to Job

**Web Interface:**
1. Upload resume
2. Go to Job Matching tab
3. Paste job description
4. Click "Analyze Match"

**CLI:**
```
Enter command: load
Enter the path to your resume file: /path/to/resume.pdf
Enter command: job
Enter the job description...
```

### Workflow 3: Prepare for Interview

**Web Interface:**
1. Upload resume
2. Go to Interview Prep tab
3. Click "Get Interview Tips"

**CLI:**
```
Enter command: load
Enter the path to your resume file: /path/to/resume.pdf
Enter command: interview
```

## 🛠️ Configuration

Edit `config.py` or create `.env` to customize:
- `HF_MODEL_NAME` - Hugging Face model to use:
  - `tiiuae/falcon-rw-1b` (default, 1B params, fast, ~2GB VRAM)
  - `TinyLlama/TinyLlama-1.1B-Chat-v1.0` (1.1B params, alternative, ~2GB VRAM)
  - `mistralai/Mistral-7B-Instruct-v0.2` (7B params, better quality, ~8GB+ VRAM)
- `USE_QUANTIZATION` - Enable 8-bit quantization for lower memory usage
- `MAX_RESUME_SIZE` - Maximum file size (default: 5MB)
- `ALLOWED_EXTENSIONS` - Supported file types
- `CHAT_HISTORY_LIMIT` - Number of messages to remember

## 📝 Supported File Formats

- PDF (`.pdf`)
- Microsoft Word (`.docx`)
- Plain Text (`.txt`)

## 🔐 Security Notes

- Never commit your `.env` file with API keys
- Keep your Anthropic API key private
- Consider rate limiting for production use

## 🐛 Troubleshooting

### "ImportError: No module named 'transformers'"
- Run: `pip install -r requirements.txt`

### "CUDA out of memory" (if using GPU)
- Use the smaller TinyLlama model (default)
- Or enable quantization: `USE_QUANTIZATION=True` in `.env`
- Or reduce `max_length` in `hf_agent.py`

### Model takes too long to download
- The first run downloads the model (~2-15GB depending on model choice)
- Subsequent runs use the cached model
- Check your internet connection and available disk space

### "File not found" (CLI)
- Use the full absolute path to your resume file
- Check that the file exists

## 📦 Dependencies

- **transformers** - Hugging Face model library
- **torch** - PyTorch for inference
- **streamlit** - Web interface framework
- **python-dotenv** - Environment variable management
- **pydantic** - Data validation
- **PyPDF2** - PDF parsing
- **python-docx** - DOCX file handling
- **accelerate** - Distributed inference
- **safetensors** - Secure model loading

## 🎓 Example Questions for the Chat

- "What are my key strengths from this resume?"
- "How can I improve my resume for a senior role?"
- "What industries would be a good fit for me?"
- "How should I explain this gap in my employment?"
- "What technical skills should I learn next?"

## 📈 Future Enhancements

- [ ] Resume template generation
- [ ] LinkedIn profile analysis
- [ ] Salary negotiation guide
- [ ] Career path recommendations
- [ ] Cover letter generation
- [ ] Database for job history tracking
- [ ] Multi-language support
- [ ] Integration with job boards

## 📄 License

MIT License - Feel free to use this project for personal or commercial purposes.

## 🤝 Support

For issues or questions:
1. Check the Troubleshooting section
2. Verify all dependencies are installed: `pip install -r requirements.txt`
3. Check available disk space for model download
4. Review configuration in `config.py`

## 🚀 Getting Started Quickly

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. (Optional) Create .env for custom model
# Copy .env.example to .env and edit if needed

# 3. Test your setup
python test.py

# 4. Run the web interface (recommended)
streamlit run app.py

# OR run the CLI interface
python cli.py
```

No API keys required! Everything runs locally on your machine.
