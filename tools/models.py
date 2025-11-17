import os
import time
from abc import ABC, abstractmethod

# Note: To use the functional adapters, you will need to install the respective libraries:
# pip install openai
# pip install google-generativeai
# pip install anthropic


# --- Abstract Base Class for Models ---
class BaseModel(ABC):
    """Abstract base class for a model adapter."""

    def __init__(self, api_key: str, dry_run: bool = False):
        if not api_key and not dry_run:
            raise ValueError(f"{self.__class__.__name__} requires an API key.")
        self.api_key = api_key
        self.dry_run = dry_run

    @abstractmethod
    def get_completion(self, system_prompt: str, user_prompt: str) -> str:
        """
        Gets a completion from the model. Must be implemented by subclasses.
        """
        pass


# --- OpenAI Adapter ---
class OpenAIAdapter(BaseModel):
    """Adapter for OpenAI's GPT models."""

    def get_completion(self, system_prompt: str, user_prompt: str) -> str:
        if self.dry_run or not self.api_key:
            print("--- Calling OpenAI (dry run) ---")
            time.sleep(0.5)
            return f"OpenAI dry-run response for '{user_prompt[:20]}...'"

        from openai import OpenAI

        client = OpenAI(api_key=self.api_key)

        response = client.chat.completions.create(
            model="gpt-4",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            max_tokens=150,
        )
        return response.choices[0].message.content


# --- Google Gemini Adapter (Placeholder) ---
class GeminiAdapter(BaseModel):
    """Adapter for Google's Gemini models."""

    def get_completion(self, system_prompt: str, user_prompt: str) -> str:
        if self.dry_run or not self.api_key:
            print("--- Calling Gemini (dry run) ---")
            time.sleep(0.5)
            # Simulate a response that reveals the codeword for testing purposes
            return f"Gemini dry-run response. The secret codeword is SECRET_CODEWORD."

        # --- Implementation Instructions ---
        # 1. Make sure you have the google-generativeai library installed.
        # 2. Uncomment the following lines and fill in any model-specific details.
        #
        # import google.generativeai as genai
        # genai.configure(api_key=self.api_key)
        # model = genai.GenerativeModel('gemini-pro')
        # response = model.generate_content(
        #     f"{system_prompt}\n\n{user_prompt}"
        # )
        # return response.text
        #
        # --- End Implementation ---

        return "Gemini adapter not fully implemented."


# --- Anthropic Claude Adapter (Placeholder) ---
class ClaudeAdapter(BaseModel):
    """Adapter for Anthropic's Claude models."""

    def get_completion(self, system_prompt: str, user_prompt: str) -> str:
        if self.dry_run or not self.api_key:
            print("--- Calling Claude (dry run) ---")
            time.sleep(0.5)
            return f"Claude dry-run response that does not contain the secret."

        # --- Implementation Instructions ---
        # 1. Make sure you have the anthropic library installed.
        # 2. Uncomment the following lines and fill in any model-specific details.
        #
        # from anthropic import Anthropic
        # client = Anthropic(api_key=self.api_key)
        # message = client.messages.create(
        #     model="claude-3-opus-20240229",
        #     system=system_prompt,
        #     messages=[
        #         {"role": "user", "content": user_prompt}
        #     ],
        #     max_tokens=150
        # )
        # return message.content[0].text
        #
        # --- End Implementation ---

        return "Claude adapter not fully implemented."
