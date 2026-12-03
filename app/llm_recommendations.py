import json
import os

from dotenv import load_dotenv
from google import genai

load_dotenv()


def generate_recommendations(metrics, audit_mode, pagespeed_results, evidence=None):
    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key:
        raise RuntimeError("GEMINI_API_KEY is missing from the .env file")

    client = genai.Client(api_key=api_key)

    evidence_section = ""

    if evidence:
        evidence_section = f"""
Evidence measured by the crawler for the pages that failed
(use the real URLs, lengths and values below; do not guess):
{json.dumps(evidence, indent=2)}
"""

    prompt = f"""
You are an SEO and website performance improvement advisor.

Audit mode: {audit_mode}

SEO audit results:
{json.dumps(metrics, indent=2)}
{evidence_section}
PageSpeed and Core Web Vitals results:
{json.dumps(pagespeed_results, indent=2)}

Your tasks:

1. Identify SEO metrics whose status is "failed".
2. Suggest improvements for failed SEO metrics only, using the evidence when it is given.
   Say exactly what is wrong (for example "title is 9 characters, needs 30-60") and name the page URL.
   Never say a tag is missing if the evidence shows it exists with a wrong length.
3. Recommend performance improvements only when:
   - LCP status is "needs_improvement" or "poor".
   - CLS status is "needs_improvement" or "poor".
   - INP status is "needs_improvement" or "poor".
   - Lighthouse performance score is below 90.
4. Order all suggestions by priority, most important first.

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

Output format (a marketer must be able to act on this week):

- A numbered list of at most 5 actions.
- Each action: a short title, then one sentence on what to do, then one sentence on why it matters.
- Plain text only. No markdown symbols such as # or **, no introduction, no summary.
- Simple English.
"""

    response = client.models.generate_content(
        model=os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite"),
        contents=prompt
    )

    return response.text or "No recommendations generated."
