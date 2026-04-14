"""Hugging Face Inference API-based agent for resume analysis."""

from huggingface_hub import InferenceClient
from typing import Optional
import logging
import os

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class HFResumeAgent:
    """Hugging Face-based agent using the Inference API for resume analysis."""

    # Recommended model for the Inference API
    DEFAULT_MODEL = "google/flan-t5-base"

    def __init__(self, model_name: str = None, api_token: str = None):
        """
        Initialize the HF Resume Agent using the Hugging Face Inference API.

        Args:
            model_name: Model to use. Defaults to a recommended lightweight model.
            api_token: Your Hugging Face API token.
        """
        if model_name is None:
            model_name = self.DEFAULT_MODEL

        if api_token is None:
            raise ValueError("Hugging Face API token is required.")

        self.model_name = model_name
        self.resume_context = None
        self.conversation_history = []
        
        logger.info(f"Initializing Inference API client for model: {model_name}")
        
        try:
            self.client = InferenceClient(model=self.model_name, token=api_token)
            logger.info("Inference API client initialized successfully!")

        except Exception as e:
            logger.error(f"Error initializing Inference API client: {str(e)}")
            raise

    def set_resume_context(self, resume_text: str) -> None:
        """Set the resume text as context for analysis."""
        self.resume_context = resume_text
        self.conversation_history = []
        logger.info("Resume context set")

    def _generate_response(self, prompt: str) -> str:
        """
        Generate a response using the Hugging Face Inference API.

        Args:
            prompt: The input prompt for the model.

        Returns:
            The generated text response.
        """
        try:
            logger.info("Generating response from Inference API...")
            # Use the text_generation method from the client
            response = self.client.text_generation(
                prompt,
                max_new_tokens=250,  # Adjust as needed
                temperature=0.7,
                top_p=0.95,
                repetition_penalty=1.2,
            )
            logger.info("Response received successfully.")
            return response
        except Exception as e:
            logger.error(f"Error during API call: {str(e)}")
            return "Sorry, I encountered an error while generating a response."

    def chat(self, user_query: str) -> str:
        """
        Engage in a conversation about the resume.

        Args:
            user_query: The user's question or message.

        Returns:
            The agent's response.
        """
        if self.resume_context is None:
            return "Please upload a resume first."

        # Construct the prompt with conversation history
        prompt = f"Resume Content:\n{self.resume_context}\n\n"
        
        # Add conversation history to the prompt
        for user_msg, agent_msg in self.conversation_history:
            prompt += f"User: {user_msg}\nAgent: {agent_msg}\n"
            
        prompt += f"User: {user_query}\nAgent:"

        # Generate response
        agent_response = self._generate_response(prompt)

        # Update conversation history
        self.conversation_history.append((user_query, agent_response))

        return agent_response
