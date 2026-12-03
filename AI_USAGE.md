# AI_USAGE.md

## Tools I used, and for what

- **ChatGPT:** planning the structure, writing the first version of the code, tests and documents.
- **Claude:** a later code review, explaining the code to me, and helping with the improvements.
- **Gemini (inside the app):** turns the finished audit results into recommendations. It never calculates a metric or the score.

## Cases where the AI was wrong or poor

1. **Broken-link check.** The code ChatGPT wrote only retried a link with GET when HEAD returned 403, 405 or 501, so a server that answers HEAD with 400 was reported as broken. It also kept only the first 30 links on each page (`[:30]`), so a page could look clean without all its links being checked. I did not notice this myself. It came out in a line-by-line review of `crawler.py` with Claude, when I asked why GitHub's `/marketplace` returned 400. Fix: confirm any error with GET, check all links, and check each link once.
2. **A test that never ran.** Two tests had the same name, `test_audit_uses_technical_mode_when_crawling_disallowed`. Python keeps only the last one, so the first was silently skipped while the passed-test count still looked healthy. Listing the test names showed it. Some tests could also have called the real PageSpeed and Gemini APIs. I renamed one test and added `tests/conftest.py` to stub both.
3. **Recommendations for metrics that passed.** Early Gemini output suggested fixing things that were fine. I saw it by comparing the text with the audit JSON. I fixed it with strict prompt rules (failed metrics only, ignore `not_evaluated` and unavailable data).

## What I checked myself, without AI

I ran the audit with `curl` and compared the title and description lengths for the crawled pages against the pages themselves. I did this by hand because the AI cannot see the live website, and these numbers are the core of the product. One run saved an HTML error page instead of JSON: my network's proxy had caught the request before it reached my app. `curl --noproxy "*"` fixed it.

## With one more day

- Add an AI-search check for GPTBot, PerplexityBot and ClaudeBot access in robots.txt.
- Find pages through `sitemap.xml` and crawl more than 10.
- Support JavaScript-rendered sites.
- Make Gemini return structured JSON, and test a whole crawl against a fake website.
