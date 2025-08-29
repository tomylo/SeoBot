# File: utils.py
# Description: Universal function for calling different AI models and setting up API keys.

import os
import google.generativeai as genai
import openai

def setup_apis(config):
    """Configures the API clients from the provided config dictionary."""
    print("--- [Util] Setting up API Keys ---")
    try:
        if config.get("GEMINI_API_KEY"):
            genai.configure(api_key=config["GEMINI_API_KEY"])
            print("   > Gemini API key configured.")
        else:
            # Fallback to environment variables
            genai.configure(api_key=os.getenv("GEMINI_API_KEY"))
            print("   > Gemini API key configured from environment variable.")
    except Exception as e:
        print(f"   🚨 WARNING: Could not configure Gemini API. Error: {e}")

    try:
        if config.get("OPENAI_API_KEY"):
            openai.api_key = config["OPENAI_API_KEY"]
            print("   > OpenAI API key configured.")
        else:
            # Fallback to environment variables
            openai.api_key = os.getenv("OPENAI_API_KEY")
            print("   > OpenAI API key configured from environment variable.")
    except Exception as e:
        print(f"   🚨 WARNING: Could not configure OpenAI API. Error: {e}")


def call_generative_ai(model_choice, system_prompt, user_prompt):
    """
    Calls the selected AI model (Gemini or OpenAI) and returns the result.
    """
    print(f"   > [AI Call] Attempting to call {model_choice.upper()}...")
    try:
        if model_choice == 'gemini':
            model = genai.GenerativeModel('gemini-1.5-pro-latest')
            full_prompt = f"{system_prompt}\n\n{user_prompt}"
            response = model.generate_content(full_prompt)
            print("   > [AI Call] Successfully received response from Gemini.")
            return response.text

        elif model_choice == 'openai':
            response = openai.chat.completions.create(
                model="gpt-4o",
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ]
            )
            print("   > [AI Call] Successfully received response from OpenAI.")
            return response.choices[0].message.content
    except Exception as e:
        print(f"   🚨 ERROR during API call to {model_choice}: {e}")
        return None