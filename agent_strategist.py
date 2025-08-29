# File: agent_strategist.py
# Description: Agent for creating a detailed SEO content brief.

from utils import call_generative_ai


class StrategistAgent:
    def __init__(self, config):
        self.config = config
        print("🧠 Strategist Agent Initialized")

    def run(self, topic):
        """Creates an SEO brief for a given topic."""
        print(f"--- [Agent Strategist] Running for topic: '{topic}' ---")

        system_prompt = self.config.get("CUSTOM_STRATEGIST_PROMPT_SYSTEM") or \
                        "You are an expert SEO strategist. Create a detailed, actionable content brief."

        user_prompt = f"""
        Topic: "{topic}"
        Niche: "{self.config['YOUR_NICHE']}"

        Generate a comprehensive SEO content brief in Markdown format with these sections:
        ### Primary Keyword
        ### LSI Keywords (List 10-15 related terms)
        ### User Questions (List 5-7 key questions)
        ### Suggested Titles (Provide 3 options)
        ### Suggested Structure (H1 and H2 headings)
        """

        brief = call_generative_ai(self.config['AI_MODEL'], system_prompt, user_prompt)
        if brief:
            print("   > SEO Brief created successfully.")
        else:
            print("   🚨 ERROR: Failed to create SEO brief.")
        print("--- [Agent Strategist] Finished ---")
        return brief