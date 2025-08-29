# File: agent_filter.py
# Description: Agent for filtering topics based on relevance to a niche.

from utils import call_generative_ai
import time


class FilterAgent:
    def __init__(self, config):
        self.config = config
        print("🛡️  Filter Agent initialized.")

    def _is_relevant(self, topic):
        """Checks a single topic for relevance."""
        print(f"   🔎 Filter: Checking relevance of topic: '{topic}'...")
        system_prompt = "You are an expert content strategist. Your task is to determine if a news topic is relevant to a specific business niche."
        user_prompt = f"Is the news topic '{topic}' relevant for a blog about '{self.config['YOUR_NICHE']}'? Answer with only one word: 'Yes' or 'No'."

        response = call_generative_ai(self.config['AI_MODEL'], system_prompt, user_prompt)

        if response and 'yes' in response.strip().lower():
            print("      -> ✅ Relevant.")
            return True
        else:
            print("      -> ❌ Not relevant.")
            return False

    def run(self, topics):
        """Filters a list of topics and returns only the relevant ones."""
        print("\n🛡️  Filter: Starting relevance check...")
        relevant_topics = []
        for topic in topics:
            if self._is_relevant(topic):
                relevant_topics.append(topic)
            # Use pause from config, fallback to a default
            time.sleep(self.config.get('API_PAUSE_SECONDS', 3))

        print(f"   > Filter complete. Found {len(relevant_topics)} relevant topics.")
        return relevant_topics
