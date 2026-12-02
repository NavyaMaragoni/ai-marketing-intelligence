import json
import os

from dotenv import load_dotenv
from google import genai

load_dotenv()


def generate_recommendations(metrics, audit_mode):
    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key:
        raise RuntimeError("GEMINI_API_KEY is missing from the .env file")

    client = genai.Client(api_key=api_key)

    prompt = f"""
You are an SEO improvement advisor.

Audit mode: {audit_mode}

Audit results:
{json.dumps(metrics, indent=2)}

Your tasks:
1. Identify metrics whose status is "failed".
2. Suggest improvements ONLY for failed metrics.
3. Arrange suggestions by priority, from highest to lowest.
4. Explain each suggestion in simple English.
5. Explain why each improvement matters.

Strict rules:
- Use only the supplied audit results.
- NEVER recommend improvements for metrics with status "passed".
- Ignore metrics with status "not_evaluated".
- Do not invent problems, measurements, or missing information.
- Do not calculate or change the SEO score.
- Suggest fewer than 5 improvements if fewer than 5 metrics have failed.
- If no metrics have failed, clearly state that no improvements are required based on the evaluated metrics.
- Give practical and actionable suggestions.
"""
    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt
    )

    return response.text or "No recommendations generated."
