# DECISIONS.md

## 1. Assumptions I made, and why

1. **Crawl at most 10 pages.** A website has no natural end, and every page's links are also checked, so 10 keeps one audit to a few minutes. The result is a sample, not the whole site.
2. **"Internal link" means the same host, ignoring a leading `www.`.** `blog.site.com` counts as external. This is a simple rule I can explain, but it is a judgement.
3. **Title and meta description are measured per page.** The metric only *passes* if every page passes, but its *score* is the percentage of pages that pass, so one bad page is not scored like ten bad pages.
4. **The overall score is a weighted average of five percentages:** title/meta 25, broken links 25, indexability 20, headings 15, structured data 15. The two metrics the assignment requires get the most weight. The weights are my own judgement; there is no official formula. The code calculates the score and Gemini never touches it.
5. **A link is broken if it returns 4xx/5xx or cannot be reached.** HEAD is faster, but some servers answer it wrongly, so any HEAD error is confirmed with a normal GET first. Every unique link is checked once and reported on each page where it was found.
6. **Polite crawling:** robots.txt is obeyed, with a 0.2 s delay and 5 parallel link checks.
7. **Unavailable data is not a failure.** If a metric cannot be evaluated it is marked `not_evaluated` and left out of the score.
8. **Local and private addresses are rejected** (HTTP 422), so the app cannot be used to make our server call internal addresses.

## 2. Unclear or missing in the brief, and how I resolved it

- **No score formula:** I designed the weighted one above.
- **"For each page" vs one answer for the site:** I report both, per page and a site-level status plus percentage.
- **How much of the site to crawl:** a 10-page limit.
- **Sites that block bots** (GitHub answered some requests with 400/403): I added a technical-audit mode and report these cases honestly instead of calling the site broken.
- **Which three extra metrics:** I chose indexability, heading structure and structured data.

## 3. Three choices I would most want to revisit

1. **The three extra metrics.** The brief welcomes AI-search signals, and I did not include one beyond structured data. I would add whether robots.txt allows AI crawlers such as GPTBot.
2. **The weights.** They are reasonable guesses, not tested against real search results.
3. **Scope.** PageSpeed and the technical-audit mode were not asked for and they add complexity. A 10-page sample also limits how far the GitHub results can be trusted.
