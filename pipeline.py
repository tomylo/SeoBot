# File: pipeline.py
# Description: The core logic of the content creation pipeline. (REVISED for dependency injection)

import time
from datetime import datetime
import os


# No agent imports here anymore! This breaks the circular dependency.

def run_content_pipeline(config, scout, filter_agent, strategist, writer, auditor):
    """
    The main pipeline function that takes a configuration and initialized agent instances.
    Returns a dictionary with the final result.
    """
    try:
        print(f"\n{'=' * 20} PIPELINE STARTED {'=' * 20}")
        print(f"Configuration: AI_MODEL='{config['AI_MODEL']}', LANGUAGE='{config['LANGUAGE']}'")

        # === Agent 1: Scout for topics ===
        potential_topics = scout.run()
        if not potential_topics:
            return {"status": "error", "message": "Pipeline stopped: Scout found no topics."}

        # === Agent 2: Filter for relevance ===
        relevant_topics = filter_agent.run(potential_topics)
        if not relevant_topics:
            return {"status": "error", "message": "Pipeline stopped: Filter found no relevant topics."}

        # We process the first relevant topic found. This can be expanded to a loop.
        topic_to_process = relevant_topics[0]
        print(f"\n--- [Pipeline] Topic selected for processing: '{topic_to_process}' ---")

        # === Agent 3: Create SEO Brief ===
        seo_brief = strategist.run(topic_to_process)
        if not seo_brief:
            return {"status": "error",
                    "message": f"Pipeline stopped: Strategist failed for topic '{topic_to_process}'."}

        # === Agent 4: Write the first draft ===
        article_draft = writer.run(seo_brief)
        if not article_draft:
            return {"status": "error", "message": f"Pipeline stopped: Writer failed for topic '{topic_to_process}'."}

        # === Agent 5: Audit the draft ===
        audit_report = auditor.run(article_draft, seo_brief)

        # === Decision Logic: Revision loop ===
        final_article = article_draft
        if not audit_report['lsi_check']['passed']:
            print("   > 🚨 Audit failed on LSI keywords. Sending for revision...")
            feedback = audit_report['lsi_check']['result']
            revised_article = writer.run(seo_brief, feedback=feedback)

            if revised_article:
                final_article = revised_article
                print("\n--- [Pipeline] Re-auditing revised article ---")
                final_audit_report = auditor.run(final_article, seo_brief)
            else:
                print("   > ⚠️ Revision failed. Using original draft.")
        else:
            print("   > ✅ Audit passed!")

        # === Save the final result ===
        output_dir = config.get('OUTPUT_DIR', 'final_articles')
        if not os.path.exists(output_dir):
            os.makedirs(output_dir)

        safe_filename = "".join([c for c in topic_to_process if c.isalnum() or c == ' ']).rstrip().replace(" ", "_")
        filepath = os.path.join(output_dir, f"{datetime.now().strftime('%Y%m%d')}_{safe_filename[:50]}.md")

        with open(filepath, "w", encoding="utf-8") as f:
            f.write(f"# Article on: {topic_to_process}\n\n")
            f.write("--- SEO BRIEF ---\n")
            f.write(seo_brief)
            f.write("\n\n--- FINAL ARTICLE ---\n")
            f.write(final_article)

        print(f"\n💾 Final output saved to: {filepath}")
        print(f"{'=' * 20} PIPELINE FINISHED {'=' * 20}")

        return {
            "status": "success",
            "message": "Pipeline completed successfully.",
            "filepath": filepath,
            "topic": topic_to_process,
            "final_article": final_article,
            "audit_report": audit_report
        }
    except Exception as e:
        print(f"🚨 A critical error occurred in the pipeline: {e}")
        return {"status": "error", "message": f"A critical error occurred: {e}"}

