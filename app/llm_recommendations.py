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
1. Identify problems in the audit results.
2. Suggest up to 5 improvements.
3. Arrange improvements by priority.
4. Explain each suggestion in simple English.
5. Explain why each improvement matters.

Rules:
- Use only the supplied audit results.
- Do not invent problems or measurements.
- Do not calculate or change the SEO score.
- Do not treat unevaluated metrics as failures.
- Give practical suggestions.
"""

    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt
    )

    return response.text or "No recommendations generated."
