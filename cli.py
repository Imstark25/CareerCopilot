#!/usr/bin/env python3
"""Command-line interface for the Resume Analyzer Chatbot."""

import sys
from pathlib import Path
from resume_analyzer import ResumeParser, ResumeAnalyzer
from hf_agent import HFResumeAgent


class ResumeChatbotCLI:
    """CLI for the Resume Analyzer Chatbot."""

    def __init__(self):
        print("🤖 Initializing AI model...")
        self.agent = HFResumeAgent()
        self.resume_loaded = False

    def print_banner(self):
        """Print welcome banner."""
        print("\n" + "=" * 60)
        print("  LLM-based Smart Resume Analyzer & Chatbot")
        print("  Powered by Open-source Hugging Face LLM")
        print("=" * 60)
        print()

    def print_menu(self):
        """Print main menu."""
        print("\nAvailable Commands:")
        print("1. load     - Load a resume file")
        print("2. analyze  - Analyze loaded resume")
        print("3. chat     - Chat with the resume agent")
        print("4. job      - Analyze resume for a job description")
        print("5. suggest  - Get job role suggestions")
        print("6. interview - Get interview preparation tips")
        print("7. feedback - Get detailed resume feedback")
        print("8. clear    - Clear conversation history")
        print("9. help     - Show this menu")
        print("0. exit     - Exit the program")
        print()

    def load_resume(self):
        """Load a resume file."""
        file_path = input("Enter the path to your resume file: ").strip()

        if not Path(file_path).exists():
            print(f"Error: File not found: {file_path}")
            return

        try:
            resume_text = ResumeParser.parse_resume(file_path)
            self.agent.set_resume_context(resume_text)
            self.resume_loaded = True

            # Show summary
            summary = ResumeAnalyzer.get_resume_summary(resume_text)
            print("\n✓ Resume loaded successfully!")
            print(f"  Email: {summary['email'] or 'Not found'}")
            print(f"  Phone: {summary['phone'] or 'Not found'}")
            print(f"  Skills found: {len(summary['skills'])}")
            if summary['skills']:
                print(f"  Sample skills: {', '.join(summary['skills'][:5])}")

        except Exception as e:
            print(f"Error loading resume: {str(e)}")

    def analyze_resume(self):
        """Analyze the loaded resume."""
        if not self.resume_loaded:
            print("Error: No resume loaded. Please load a resume first.")
            return

        try:
            print("\n⏳ Analyzing resume...")
            feedback = self.agent.analyze_resume()
            print("\n" + "=" * 60)
            print("RESUME FEEDBACK")
            print("=" * 60)
            print(feedback)
        except Exception as e:
            print(f"Error analyzing resume: {str(e)}")

    def chat_with_agent(self):
        """Chat with the resume agent."""
        if not self.resume_loaded:
            print("Error: No resume loaded. Please load a resume first.")
            return

        print("\nEnter your question (type 'back' to return to menu):")
        while True:
            user_input = input("\nYou: ").strip()
            if user_input.lower() == "back":
                break
            if not user_input:
                continue

            try:
                response = self.agent.chat(user_input)
                print(f"\nAgent: {response}")
            except Exception as e:
                print(f"Error: {str(e)}")

    def analyze_for_job(self):
        """Analyze resume for a specific job description."""
        if not self.resume_loaded:
            print("Error: No resume loaded. Please load a resume first.")
            return

        print("Enter the job description (type 'END' on a new line when done):")
        lines = []
        while True:
            line = input()
            if line.strip().upper() == "END":
                break
            lines.append(line)

        job_description = "\n".join(lines)

        try:
            print("\n⏳ Analyzing job match...")
            analysis = self.agent.job_match(job_description)
            print("\n" + "=" * 60)
            print("JOB MATCH ANALYSIS")
            print("=" * 60)
            print(analysis)
        except Exception as e:
            print(f"Error: {str(e)}")

    def get_job_suggestions(self):
        """Get job role suggestions."""
        if not self.resume_loaded:
            print("Error: No resume loaded. Please load a resume first.")
            return

        target_roles = input("Enter target roles/industries (optional, press Enter to skip): ").strip()

        try:
            print("\n⏳ Generating suggestions...")
            suggestions = self.agent.suggest_roles(target_roles if target_roles else None)
            print("\n" + "=" * 60)
            print("JOB ROLE SUGGESTIONS")
            print("=" * 60)
            print(suggestions)
        except Exception as e:
            print(f"Error: {str(e)}")

    def get_interview_tips(self):
        """Get interview preparation tips."""
        if not self.resume_loaded:
            print("Error: No resume loaded. Please load a resume first.")
            return

        try:
            print("\n⏳ Generating interview tips...")
            tips = self.agent.interview_prep()
            print("\n" + "=" * 60)
            print("INTERVIEW PREPARATION TIPS")
            print("=" * 60)
            print(tips)
        except Exception as e:
            print(f"Error: {str(e)}")

    def run(self):
        """Run the CLI interface."""
        self.print_banner()
        print("Welcome to the LLM-based Smart Resume Analyzer!")
        print("Start by loading your resume with 'load' command.")

        while True:
            try:
                if self.resume_loaded:
                    command = input("\n[Resume Loaded] Enter command (or 'help' for menu): ").strip().lower()
                else:
                    command = input("\n[No Resume] Enter command (or 'help' for menu): ").strip().lower()

                if command == "1" or command == "load":
                    self.load_resume()
                elif command == "2" or command == "analyze":
                    self.analyze_resume()
                elif command == "3" or command == "chat":
                    self.chat_with_agent()
                elif command == "4" or command == "job":
                    self.analyze_for_job()
                elif command == "5" or command == "suggest":
                    self.get_job_suggestions()
                elif command == "6" or command == "interview":
                    self.get_interview_tips()
                elif command == "7" or command == "feedback":
                    self.analyze_resume()
                elif command == "8" or command == "clear":
                    self.agent.clear_history()
                    print("✓ Conversation history cleared")
                elif command == "9" or command == "help":
                    self.print_menu()
                elif command == "0" or command == "exit":
                    print("\nThank you for using Resume Analyzer. Goodbye!")
                    sys.exit(0)
                else:
                    print("Invalid command. Type 'help' for available commands.")

            except KeyboardInterrupt:
                print("\n\nExiting...")
                sys.exit(0)
            except Exception as e:
                print(f"Error: {str(e)}")


def main():
    """Main entry point."""
    cli = ResumeChatbotCLI()
    cli.run()


if __name__ == "__main__":
    main()
