"""Hugging Face Transformers-based agent for resume analysis using open-source LLMs."""

from transformers import AutoTokenizer, AutoModelForCausalLM, AutoModelForSeq2SeqLM
import torch
from typing import Optional
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class HFResumeAgent:
    """Hugging Face-based agent for resume analysis using open-source LLMs."""

    # Model options (choose based on your hardware)
    # Lightweight model (220M) - fastest, minimal memory ⭐
    LIGHTWEIGHT_MODEL = "google/flan-t5-base"
    # Smaller models (1-3B) - faster, less memory
    SMALL_MODEL = "tiiuae/falcon-rw-1b"
    # Alternative small model
    SMALL_ALT_MODEL = "TinyLlama/TinyLlama-1.1B-Chat-v1.0"
    # Medium model (7B) - better quality, more memory needed
    MEDIUM_MODEL = "mistralai/Mistral-7B-Instruct-v0.2"

    def __init__(self, model_name: str = None, use_quantization: bool = False):
        """
        Initialize the HF Resume Agent.

        Args:
            model_name: Model to use. Defaults to FLAN-T5 Base for lightweight performance.
            use_quantization: Use 8-bit quantization for lower memory usage.
        """
        if model_name is None:
            # Use FLAN-T5 Base by default - lightweight and fast
            model_name = self.LIGHTWEIGHT_MODEL

        self.model_name = model_name
        self.use_quantization = use_quantization
        self.resume_context = None
        self.conversation_history = []
        self.is_seq2seq = "t5" in model_name.lower()  # Detect seq2seq models

        logger.info(f"Loading model: {model_name}")
        logger.info(f"Model type: {'Seq2Seq (T5)' if self.is_seq2seq else 'Causal LM'}")
        
        try:
            # Determine device and dtype
            self.device = "cuda" if torch.cuda.is_available() else "cpu"
            logger.info(f"Using device: {self.device}")

            self._load_model(model_name)
            logger.info("Model loaded successfully!")

        except Exception as e:
            logger.error(f"Error loading model: {str(e)}")
            raise

    def _load_model(self, model_name: str):
        """Load the appropriate model type (seq2seq or causal)."""
        self.tokenizer = AutoTokenizer.from_pretrained(
            model_name,
            trust_remote_code=True,
            padding_side="left",
        )
        
        # Set pad token if not set
        if self.tokenizer.pad_token is None:
            if self.is_seq2seq:
                self.tokenizer.pad_token = self.tokenizer.eos_token
            else:
                self.tokenizer.pad_token = self.tokenizer.eos_token

        # Load model with appropriate dtype
        torch_dtype = torch.float16 if torch.cuda.is_available() else torch.float32
        
        if self.is_seq2seq:
            # Load seq2seq model (like FLAN-T5)
            self.model = AutoModelForSeq2SeqLM.from_pretrained(
                model_name,
                trust_remote_code=True,
                torch_dtype=torch_dtype,
                device_map="auto" if self.device == "cuda" else None,
            ).to(self.device)
        else:
            # Load causal language model (like Falcon, LLaMA, etc)
            self.model = AutoModelForCausalLM.from_pretrained(
                model_name,
                trust_remote_code=True,
                torch_dtype=torch_dtype,
                device_map="auto" if self.device == "cuda" else None,
            ).to(self.device)

    def set_resume_context(self, resume_text: str) -> None:
        """Set the resume text as context for analysis."""
        self.resume_context = resume_text
        self.conversation_history = []
        logger.info("Resume context set")

    def _generate_response(
        self,
        prompt: str,
        max_length: int = 512,
        temperature: float = 0.7,
        top_p: float = 0.9,
    ) -> str:
        """Generate response from the model."""
        try:
            # Tokenize input
            inputs = self.tokenizer(prompt, return_tensors="pt", truncation=True, max_length=512).to(self.device)
            
            # Generate response
            with torch.no_grad():
                if self.is_seq2seq:
                    # Seq2seq models (T5) - generate from scratch
                    outputs = self.model.generate(
                        inputs["input_ids"],
                        max_length=max_length,
                        temperature=temperature,
                        top_p=top_p,
                        do_sample=True,
                        num_beams=1,
                    )
                else:
                    # Causal models (Falcon, LLaMA) - continue from prompt
                    outputs = self.model.generate(
                        **inputs,
                        max_length=max_length,
                        temperature=temperature,
                        top_p=top_p,
                        do_sample=True,
                        eos_token_id=self.tokenizer.eos_token_id,
                        pad_token_id=self.tokenizer.pad_token_id,
                    )
            
            # Decode response
            response = self.tokenizer.decode(outputs[0], skip_special_tokens=True)
            
            # For causal models, remove the prompt from the response
            if not self.is_seq2seq and prompt in response:
                response = response[len(prompt):].strip()
            
            return response
        except Exception as e:
            logger.error(f"Error generating response: {str(e)}")
            return f"Error generating response: {str(e)}"

    def analyze_resume(self) -> str:
        """Analyze the loaded resume and provide feedback."""
        if not self.resume_context:
            return "Error: No resume loaded. Please load a resume first."

        # Truncate resume if too long to avoid token limit issues
        resume_snippet = self.resume_context[:2000]

        prompt = f"""Analyze this resume and provide structured feedback:

RESUME:
{resume_snippet}

Provide feedback in the following format:
1. STRENGTHS (2-3 key strengths):
2. AREAS FOR IMPROVEMENT (2-3 areas):
3. MISSING SECTIONS (important sections not found):
4. FORMATTING FEEDBACK (structure and presentation):
5. RECOMMENDATIONS (specific actions to improve the resume):

Feedback:"""

        return self._generate_response(prompt, max_length=1500)

    def job_match(self, job_description: str) -> str:
        """Analyze how well the resume matches a job description."""
        if not self.resume_context:
            return "Error: No resume loaded. Please load a resume first."

        # Truncate both for token limits
        resume_snippet = self.resume_context[:1500]
        job_snippet = job_description[:1500]

        prompt = f"""Analyze how well this resume matches the job description.

RESUME (excerpt):
{resume_snippet}

JOB DESCRIPTION (excerpt):
{job_snippet}

Provide analysis in this format:
MATCH PERCENTAGE: [0-100%]
MATCHING SKILLS: [list skills that match]
MISSING SKILLS: [list important skills not found in resume]
KEY STRENGTHS TO HIGHLIGHT: [relevant achievements to emphasize]
RECOMMENDATIONS: [how to improve application for this role]

Analysis:"""

        return self._generate_response(prompt, max_length=1500)

    def suggest_roles(self, target_industries: Optional[str] = None) -> str:
        """Suggest suitable job roles based on the resume."""
        if not self.resume_context:
            return "Error: No resume loaded. Please load a resume first."

        resume_snippet = self.resume_context[:1500]
        
        industry_context = ""
        if target_industries:
            industry_context = f"\nFocus on roles in: {target_industries}\n"

        prompt = f"""Based on this resume, suggest suitable job positions and roles.{industry_context}

RESUME (excerpt):
{resume_snippet}

Suggest 5-8 suitable job roles with brief explanations (2-3 sentences each) for why these roles are a good fit.

Format each suggestion as:
ROLE: [Job Title]
WHY: [Why this is a good fit]

Suggestions:"""

        return self._generate_response(prompt, max_length=1500)

    def interview_prep(self) -> str:
        """Generate interview preparation tips based on resume."""
        if not self.resume_context:
            return "Error: No resume loaded. Please load a resume first."

        resume_snippet = self.resume_context[:1500]

        prompt = f"""Based on this resume, provide interview preparation tips.

RESUME (excerpt):
{resume_snippet}

Provide tips in this format:
1. COMMON QUESTIONS YOU'LL BE ASKED (3-4 likely questions):
2. HOW TO EXPLAIN YOUR CAREER PROGRESSION:
3. KEY ACHIEVEMENTS TO HIGHLIGHT (2-3 strengths to emphasize):
4. POTENTIAL WEAKNESSES TO ADDRESS:
5. QUESTIONS TO ASK THE INTERVIEWER:

Tips:"""

        return self._generate_response(prompt, max_length=1500)

    def chat(self, user_message: str) -> str:
        """Have a conversation about the resume."""
        if not self.resume_context:
            return "Error: No resume loaded. Please load a resume first."

        # Add to conversation history
        self.conversation_history.append({"role": "user", "content": user_message})

        # Limit history to last 5 exchanges to avoid token limit
        if len(self.conversation_history) > 10:
            self.conversation_history = self.conversation_history[-10:]

        # Build context from conversation history
        context_lines = []
        for msg in self.conversation_history[:-1]:
            role = "User" if msg["role"] == "user" else "Assistant"
            context_lines.append(f"{role}: {msg['content'][:500]}")

        history_context = "\n".join(context_lines[-4:]) if context_lines else ""

        resume_snippet = self.resume_context[:1000]

        if history_context:
            prompt = f"""You are a helpful resume advisor. Based on the resume and conversation history, answer the user's question.

RESUME (excerpt):
{resume_snippet}

CONVERSATION HISTORY:
{history_context}

USER: {user_message}

ASSISTANT:"""
        else:
            prompt = f"""You are a helpful resume advisor. Answer the user's question about their resume.

RESUME (excerpt):
{resume_snippet}

USER: {user_message}

ASSISTANT:"""

        response = self._generate_response(prompt, max_length=800, temperature=0.7)
        
        # Add to history
        self.conversation_history.append({"role": "assistant", "content": response})

        return response

    def clear_history(self) -> None:
        """Clear conversation history but keep resume context."""
        self.conversation_history = []
        logger.info("Conversation history cleared")

    @staticmethod
    def get_available_models() -> dict:
        """Return available model options."""
        return {
            "small": {
                "name": HFResumeAgent.SMALL_MODEL,
                "description": "TinyLlama (1.1B) - Fast, low memory, recommended for most users",
            },
            "medium": {
                "name": HFResumeAgent.MEDIUM_MODEL,
                "description": "Mistral-7B (7B) - Better quality, requires more memory (8GB+ VRAM)",
            },
        }
