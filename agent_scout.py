# File: agent_scout.py
# Description: Agent for generating blog topic ideas.

from utils import call_generative_ai


class ScoutAgent:
    def __init__(self, config):
        self.config = config
        # DEBUG: Confirm agent initialization
        print("🕵️‍♂️  Scout Agent Initialized")

    def run(self):
        """Generates a list of potential blog topics."""
        print("--- [Agent Scout] Running ---")
        print(f"   > Generating {self.config['TOPICS_TO_GENERATE']} topics for niche: '{self.config['YOUR_NICHE']}'")

        system_prompt = self.config.get("CUSTOM_SCOUT_PROMPT_SYSTEM") or \
                        "You are an expert content strategist. Your task is to brainstorm engaging blog post titles."

        user_prompt = f"""
        Business Niche: "{self.config['YOUR_NICHE']}"
        Business Description: "{self.config['BUSINESS_DESCRIPTION']}"

        Please generate a list of {self.config['TOPICS_TO_GENERATE']} potential blog post titles that would attract the target audience for this business.
        Provide ONLY the list of titles, each on a new line. Do not add numbers or bullet points.
        """

        response = call_generative_ai(self.config['AI_MODEL'], system_prompt, user_prompt)

        if response:
            topics = [topic.strip() for topic in response.split('\n') if topic.strip()]
            print(f"   > Scout found {len(topics)} topic ideas.")
            print("--- [Agent Scout] Finished ---")
            return topics
        else:
            print("   🚨 ERROR: Scout failed to generate topic ideas.")
            print("--- [Agent Scout] Finished with error ---")
            return []

