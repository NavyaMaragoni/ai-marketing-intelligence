import json
import os

from dotenv import load_dotenv
from google import genai

load_dotenv()


def generate_recommendations(metrics, audit_mode, pagespeed_results):
    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key:
        raise RuntimeError("GEMINI_API_KEY is missing from the .env file")

    client = genai.Client(api_key=api_key)

    prompt = f"""
You are an SEO and website performance improvement advisor.

Audit mode: {audit_mode}

SEO audit results:
{json.dumps(metrics, indent=2)}

PageSpeed and Core Web Vitals results:
{json.dumps(pagespeed_results, indent=2)}

Your tasks:

1. Identify SEO metrics whose status is "failed".
2. Suggest improvements for failed SEO metrics only.
3. Analyze Mobile and Desktop PageSpeed results separately.
4. Recommend performance improvements when:
   - LCP status is "needs_improvement" or "poor".
   - CLS status is "needs_improvement" or "poor".
   - INP status is "needs_improvement" or "poor".
   - Lighthouse performance score is below 90.
5. Arrange all suggestions by priority.
6. Explain each suggestion in simple English.
7. Explain why each improvement matters.
8. Provide practical and actionable suggestions.

Strict rules:

- Use only the supplied audit results.
- NEVER recommend improvements for SEO metrics with status "passed".
- Ignore SEO metrics with status "not_evaluated".
- Ignore PageSpeed results with status "unavailable".
- Do not treat unavailable INP data as a failure.
- Do not invent problems, measurements, or missing information.
- Do not recommend performance improvements when the supplied performance measurements are good.
- Do not calculate or change the SEO score.
- If no improvements are needed, clearly state that no improvements are required based on the available results.
- Keep recommendations specific and easy to understand.
"""

    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt
    )

    return response.text or "No recommendations generated."
