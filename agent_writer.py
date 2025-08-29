# File: agent_writer.py
# Description: Agent for writing an article based on an SEO brief.

from utils import call_generative_ai


class WriterAgent:
    def __init__(self, config):
        self.config = config
        print("✍️  Writer Agent Initialized")

    def run(self, seo_brief, feedback=None):
        """
        Writes an article draft based on the brief.
        Can incorporate feedback for revisions.
        """
        if feedback:
            print("--- [Agent Writer] Running revision based on feedback ---")
        else:
            print("--- [Agent Writer] Running first draft generation ---")

        system_prompt = self.config.get("CUSTOM_WRITER_PROMPT_SYSTEM") or \
                        "You are an expert copywriter. Your task is to write a high-quality article strictly following the provided SEO content brief."

        user_prompt = f"""
        Write a comprehensive, engaging, and well-structured article of about 500-600 words based on the following SEO brief. Adhere to all instructions.

        --- SEO BRIEF ---
        {seo_brief}
        --- END OF BRIEF ---
        """

        # Logic for incorporating feedback on revisions
        if feedback:
            print(f"   > Incorporating feedback from the Auditor: '{feedback}'")
            user_prompt += f"\n\nIMPORTANT: Please revise the article based on the following feedback: {feedback}"

        article = call_generative_ai(self.config['AI_MODEL'], system_prompt, user_prompt)

        if article:
            print("   > Article generated successfully.")
        else:
            print("   🚨 ERROR: Failed to generate article.")

        print("--- [Agent Writer] Finished ---")
        return article

