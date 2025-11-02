import google.generativeai as genai
import os
import re
from typing import Tuple, Dict, Any
# Assuming config.py is available with API_KEY, SYSTEM_PROMPT, etc.
from config import API_KEY, SYSTEM_PROMPT, BANNED_KEYWORDS, GEMINI_CONFIG, SAFETY_SETTINGS


class GeminiModerationSystem:
    def __init__(self):
        self.api_key = API_KEY
        self.system_prompt = SYSTEM_PROMPT
        self.banned_keywords = BANNED_KEYWORDS
        self.generation_config = GEMINI_CONFIG
        self.safety_settings = SAFETY_SETTINGS

        # Validate API key
        self._validate_api_key()

        # Configure Gemini (FIXED: Removed 'api_endpoint')
        genai.configure(api_key=self.api_key)

    def _validate_api_key(self):
        """Validate the Gemini API key"""
        if not self.api_key:
            # Note: A better practice for production is to use os.getenv() for keys
            raise ValueError("Gemini API key not found. Please set API_KEY in config.py or environment.")
        print("✅ API Key validated successfully")

    def check_moderation(self, text: str) -> Tuple[bool, str]:
        """Check if text contains banned keywords"""
        if not text or not text.strip():
            # Treat empty input as safe to pass to the API call, but return message
            # The API call itself will handle the empty prompt.
            return True, "Input is empty or whitespace"

        text_lower = text.lower()
        found_keywords = []

        # \b ensures we match whole words only (e.g., 'bad' won't match 'badger')
        for keyword in self.banned_keywords:
            pattern = r'\b' + re.escape(keyword.lower()) + r'\b'
            if re.search(pattern, text_lower):
                found_keywords.append(keyword)

        if found_keywords:
            return False, f"Found banned keywords: {', '.join(found_keywords)}"

        return True, "Content is safe"

    def moderate_output(self, text: str) -> str:
        """Replace banned keywords in output with [REDACTED]"""
        if not text:
            return text

        moderated_text = text
        for keyword in self.banned_keywords:
            # Use re.sub with IGNORECASE to replace case-insensitively
            pattern = r'\b' + re.escape(keyword) + r'\b'
            moderated_text = re.sub(pattern, '[REDACTED]', moderated_text, flags=re.IGNORECASE)

        return moderated_text

    def call_gemini_api(self, user_prompt: str) -> Dict[str, Any]:
        """Make API call to Gemini AI"""
        try:
            # FIXED: Changed model to a stable, generally available model
            model_name = "gemini-2.5-flash"
            model = genai.GenerativeModel(
                model_name=model_name,
                system_instruction=self.system_prompt, # Use system_instruction argument
                generation_config=self.generation_config,
                safety_settings=self.safety_settings
            )

            # Removed concatenating system prompt with user prompt
            response = model.generate_content(user_prompt) 

            return {
                'success': True,
                'text': response.text,
                'response': response
            }

        except Exception as e:
            return {
                'success': False,
                'error': f'Gemini API request failed: {str(e)}'
            }

    def process_user_input(self, user_prompt: str) -> str:
        """Main moderation pipeline"""
        print("🔍 Checking input moderation...")

        # Step 1: Input moderation
        is_safe, message = self.check_moderation(user_prompt)
        if not is_safe:
            return "🚫 Your input violated the moderation policy. Reason: " + message

        # Step 2: Call Gemini API
        print("🤖 Calling Gemini AI...")
        api_response = self.call_gemini_api(user_prompt)

        if not api_response['success']:
            return f"❌ Error: {api_response['error']}"

        ai_response = api_response['text']

        # Step 3: Output moderation
        print("🔍 Checking output moderation...")
        # Note: This check only applies to custom banned keywords, not the
        # built-in Gemini safety settings.
        is_safe, message = self.check_moderation(ai_response)
        if not is_safe:
            print("⚠️ Output moderation triggered - redacting content...")
            ai_response = self.moderate_output(ai_response)
            ai_response += "\n\n[Note: Some content was redacted due to custom moderation policies]"

        return ai_response


def main():
    """Main entry point"""
    print("🚀 Initializing Gemini AI Moderation System...")

    try:
        moderation_system = GeminiModerationSystem()
        print("✅ Gemini AI Moderation System Initialized Successfully!")
    except Exception as e:
        print(f"❌ Initialization failed: {e}")
        return

    print("=" * 60)
    print("🤖 Gemini AI Moderation System")
    print("=" * 60)
    print("💡 Type your prompt below (type 'quit' to exit)")
    print("-" * 60)

    while True:
        try:
            user_input = input("\n👤 You: ").strip()
            if user_input.lower() in ['quit', 'exit', 'q']:
                print("\n👋 Goodbye!")
                break

            if not user_input:
                print("⚠️ Please enter a valid prompt.")
                continue

            response = moderation_system.process_user_input(user_input)
            print(f"\n🤖 AI: {response}")
            print("-" * 60)

        except KeyboardInterrupt:
            print("\n\n👋 Exiting. Goodbye!")
            break
        except Exception as e:
            print(f"❌ Unexpected error: {str(e)}")


if __name__ == "__main__":
    main()