# File: agent_auditor.py
# Description: Agent for auditing a generated article against SEO metrics and the brief.

import nltk
from nltk.tokenize import word_tokenize
from nltk.corpus import stopwords
import re
from collections import Counter
import math
import textstat


class AuditorAgent:
    def __init__(self, config):
        """Initializes the auditor with language-specific settings."""
        self.config = config
        self.language = self.config.get('LANGUAGE', 'english')

        # Setup NLTK data
        try:
            nltk.data.find('tokenizers/punkt')
            nltk.data.find('corpora/stopwords')
        except (nltk.downloader.DownloadError, LookupError):
            print("...Downloading required NLTK packages for Auditor...")
            nltk.download('punkt', quiet=True)
            nltk.download('stopwords', quiet=True)

        if self.language == 'russian':
            self.stopwords = stopwords.words("russian")
            textstat.set_lang("ru_RU")
        else:
            self.stopwords = stopwords.words("english")
            textstat.set_lang("en_US")
        print("🧐 Auditor Agent Initialized")

    def _check_lsi_keywords(self, text, brief):
        """Checks for the presence of LSI keywords from the brief in the text."""
        lsi_section = re.search(r"### LSI Keywords\s*\n(.*?)\n###", brief, re.DOTALL | re.IGNORECASE)
        if not lsi_section:
            return "LSI Keywords section not found in brief.", []

        lsi_keywords = [line.strip().replace("- ", "") for line in lsi_section.group(1).strip().split('\n') if
                        line.strip()]
        text_lower = text.lower()
        missing = [kw for kw in lsi_keywords if kw.lower() not in text_lower]

        if not missing:
            return "✅ All LSI keywords are present.", True
        else:
            return f"❌ Missing LSI keywords: {', '.join(missing)}", False

    def _check_nausea(self, text):
        """Checks the academic nausea of the text."""
        words = [word for word in word_tokenize(text.lower()) if word.isalpha() and word not in self.stopwords]
        if not words:
            return "Text too short for nausea analysis.", 0

        most_common_word = Counter(words).most_common(1)[0]
        word, count = most_common_word
        academic_nausea = math.sqrt(count)

        status = "✅ OK." if academic_nausea <= 7 else "⚠️ High! Risk of keyword stuffing."
        return f"{academic_nausea:.2f} (Most frequent word: '{word}'). {status}", academic_nausea

    def _check_water_content(self, text):
        """Checks the percentage of stop words."""
        words = [word for word in word_tokenize(text.lower()) if word.isalpha()]
        if not words:
            return "Text too short for water content analysis.", 0

        stop_words_count = len([word for word in words if word in self.stopwords])
        water_percentage = (stop_words_count / len(words)) * 100

        status = "✅ Good." if water_percentage < 40 else "⚠️ High."
        return f"{water_percentage:.2f}%. {status}", water_percentage

    def run(self, article, brief):
        """Runs a full audit on the article and returns a structured report."""
        print("--- [Agent Auditor] Running ---")
        report = {}

        lsi_result, lsi_passed = self._check_lsi_keywords(article, brief)
        report['lsi_check'] = {
            "result": lsi_result,
            "passed": lsi_passed
        }

        nausea_result, _ = self._check_nausea(article)
        report['nausea_check'] = nausea_result

        water_result, _ = self._check_water_content(article)
        report['water_check'] = water_result

        print("   > Audit complete.")
        print("--- [Agent Auditor] Finished ---")
        return report

