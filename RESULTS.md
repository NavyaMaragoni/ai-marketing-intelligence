# Project Results – AI Marketing Intelligence Assistant

This document shows the two websites I chose to test the application, why I chose them, and the audit report the app produced for each.

I deliberately picked **one website that welcomes crawlers** and **one that forbids them**, because the application has two audit modes and a good test should exercise both.

| | Website 1: GitHub | Website 2: LinkedIn |
|---|---|---|
| URL | https://github.com | https://www.linkedin.com |
| Crawling | Allowed | Not allowed |
| Audit mode triggered | SEO Audit | Technical Audit |
| Score | 20/100 (weighted SEO score) | 80/100 (technical checks passed) |

---

# Part 1: GitHub (Crawlable Website)

## 1. Website Selected

**Website:** GitHub
**URL:** https://github.com
**Audit mode:** SEO Audit (crawling allowed)

### Why I Chose GitHub

- **It is a real test, not a toy.** GitHub is one of the most visited developer platforms in the world. Testing on a site of that size shows how the application behaves on a real product website, not only on a simple page like `example.com`.
- **It has varied content.** Product pages (Copilot, Actions, Codespaces), security pages and a login page give the crawler many different pages, titles, descriptions and links to evaluate.
- **It teaches the app humility.** GitHub's servers answered some automated link checks with HTTP 400 and 403 even though the pages work for people. Investigating this showed me the difference between a genuinely broken link and a site that restricts bots, and it shaped how the app reports link problems.
- **It is personal.** The people who use GitHub are developers, which is the same community this project belongs to. Auditing the platform that will host this project felt fitting.

## 2. SEO Audit Results

I entered the GitHub URL into the application and ran an SEO audit.

**Overall SEO Score: 20/100**

The application crawled 10 pages and evaluated five SEO metrics.

| SEO Metric | Result |
|---|---|
| Title and Description | Failed |
| Broken Internal Links | Failed |
| Indexability | Passed |
| Heading Structure | Failed |
| Structured Data | Failed |

The overall score was calculated by the application's own logic using the five evaluated SEO metrics. Gemini was not responsible for calculating or changing the score.

### 2.1 Title and Meta Description Analysis

The application checked the title and meta description of every crawled page.

The configured requirements are:

- **Title:** 30–60 characters.
- **Meta description:** 70–160 characters.

The following table shows the actual measurements from the audit.

| Page URL | Title Length | Title Result | Description Length | Description Result |
|---|---:|---|---:|---|
| https://github.com/ | 70 | Failed | 186 | Failed |
| https://github.com/login | 26 | Failed | 142 | Passed |
| https://github.com/platform | 63 | Failed | 145 | Passed |
| https://github.com/features/copilot | 55 | Passed | 172 | Failed |
| https://github.com/features/actions | 79 | Failed | 149 | Passed |
| https://github.com/features/code-quality | 28 | Failed | 149 | Passed |
| https://github.com/features/codespaces | 67 | Failed | 126 | Passed |
| https://github.com/security/advanced-security/code-security | 29 | Failed | 142 | Passed |
| https://github.com/security/advanced-security/secret-protection | 33 | Passed | 142 | Passed |
| https://github.com/features | 24 | Failed | 166 | Failed |

**Summary:**
- 8 out of 10 title tags failed the configured length requirements.
- 3 out of 10 meta descriptions failed the configured length requirements.

This shows that several pages need improvements to their title tags and meta descriptions.

### 2.2 Broken Internal Links

The application identified 11 broken-link records across the crawled pages.

Each record contains the URL, HTTP response status, and the page where the link was found.

| Broken Internal URL | HTTP Status | Found On Page |
|---|---:|---|
| https://github.com/marketplace | 400 | https://github.com/ |
| https://github.com/password_reset | 403 | https://github.com/login |
| https://github.com/signup?source=login | 403 | https://github.com/login |
| https://github.com/marketplace | 400 | https://github.com/platform |
| https://github.com/marketplace | 400 | https://github.com/features/copilot |
| https://github.com/marketplace | 400 | https://github.com/features/actions |
| https://github.com/marketplace | 400 | https://github.com/features/code-quality |
| https://github.com/marketplace | 400 | https://github.com/features/codespaces |
| https://github.com/marketplace | 400 | https://github.com/security/advanced-security/code-security |
| https://github.com/marketplace | 400 | https://github.com/security/advanced-security/secret-protection |
| https://github.com/marketplace | 400 | https://github.com/features |

**Important observation:**

There are 11 failed-link records but only three unique URLs. The Marketplace URL appears on multiple pages.

HTTP 400 and 403 responses are reported as failed link checks by the application. However, they do not necessarily mean that the URLs are genuinely broken. Some websites restrict automated requests, which can affect crawler results.

### 2.3 Other SEO Metrics

The application also evaluated three additional SEO metrics.

| Metric | Result | Observation |
|---|---|---|
| Indexability | Passed | The application's indexability checks passed. |
| Heading Structure | Failed | The website did not meet the application's heading structure checks. |
| Structured Data | Failed | The application did not find the expected structured data. |

### SEO Audit Screenshot

![GitHub SEO Audit Overview](docs/images/github-audit-overview.png)

## 3. PageSpeed Results

The application also performed PageSpeed analysis for mobile and desktop devices.

### 3.1 Mobile Performance

| Metric | Result | Status |
|---|---:|---|
| Performance Score | 28/100 | Poor |
| Largest Contentful Paint (LCP) | 16,548.95 ms | Poor |
| Interaction to Next Paint (INP) | Not Available | Not Evaluated |
| Cumulative Layout Shift (CLS) | 0 | Good |

### 3.2 Desktop Performance

| Metric | Result | Status |
|---|---:|---|
| Performance Score | 43/100 | Poor |
| Largest Contentful Paint (LCP) | 3,263.81 ms | Needs Improvement |
| Interaction to Next Paint (INP) | Not Available | Not Evaluated |
| Cumulative Layout Shift (CLS) | 0.011 | Good |

The results show that GitHub received low performance scores on both mobile and desktop in this audit. Mobile LCP was particularly high.

INP was unavailable in the current PageSpeed integration because the Lighthouse lab analysis does not measure this real-user field metric. Therefore, it was not treated as a failed metric.

### PageSpeed Screenshot

![GitHub PageSpeed Results](docs/images/github-pagespeed.png)

## 4. AI-Generated Recommendations

After completing the audit, the application passed the SEO and PageSpeed findings to Google Gemini.

Gemini generated a prioritized improvement report based on the actual audit results.

### Priority 1 – High Priority

1. **Fix Broken Internal Links:** Investigate the Marketplace URLs returning HTTP 400 and the password reset and signup URLs returning HTTP 403.

2. **Optimize Title and Description Tags:** Review title tags and meta descriptions that do not meet the configured character-length requirements.

3. **Improve Mobile Performance:** Optimize images, reduce render-blocking resources, and improve content loading to reduce mobile LCP.

4. **Fix Heading Structure:** Review heading hierarchy and ensure headings are organized clearly.

5. **Fix Structured Data:** Review structured data implementation and correct missing or invalid markup where necessary.

### Priority 2 – Medium Priority

6. **Improve Desktop Performance:** Optimize server response times, prioritize important visual resources, and reduce scripts that delay page loading.

These recommendations help users understand which issues should be investigated first and what improvements may be useful.

The AI generates suggestions only. It does not modify the website, calculate SEO metrics, or change the overall SEO score.

### AI Recommendations Screenshots

![AI Recommendations - Part 1](docs/images/github-ai-recommendations-1.png)

![AI Recommendations - Part 2](docs/images/github-ai-recommendations-2.png)

---

# Part 2: LinkedIn (Non-Crawlable Website)

## 5. Website Selected

**Website:** LinkedIn
**URL:** https://www.linkedin.com
**Audit mode:** Technical Audit (crawling not allowed)

### Why I Chose LinkedIn

- **It says "no" to crawlers, loudly.** LinkedIn's `robots.txt` file contains **4,481 disallow rules**, and it ends with a rule that closes the whole site to any crawler that is not specifically named: `User-agent: *` followed by `Disallow: /`. It also states that using automated means to access LinkedIn without permission is prohibited. That makes it a clear, real-world example of a website that must not be crawled.
- **It tests the part of the app that matters most.** Anyone can audit a site that is open to crawlers. The harder question is what a tool does when a site says no. A weaker tool would scrape anyway, or crash. This application respects the rule, switches to **Technical Audit** mode, and still delivers a useful report.
- **It shows responsible engineering.** A marketing tool that ignores a website's crawling rules can cause legal and ethical problems for its users. Choosing LinkedIn lets me demonstrate that the application was designed to respect `robots.txt` and not just to collect as much data as possible.
- **It proves the second audit mode works on a famous site.** LinkedIn is a site every recruiter already knows. Seeing the app handle it gracefully, with a score, technical checks, performance numbers and AI recommendations, shows the design works outside a simple demo.

Choosing one open site and one closed site means the two audit modes are tested against two real websites.

## 6. Technical Audit Results

I entered the LinkedIn URL into the application. Because crawling is not allowed, the application did not crawl pages. It ran the technical checks that do not need crawling.

**Overall Score: 80/100**
**Audit type:** Technical Audit

The score is the share of technical checks that passed: 4 of 5 checks passed, so 80%. This is a different calculation from the weighted SEO score used in the SEO Audit, so the two scores should not be compared directly.

| Technical Check | Result | Details |
|---|---|---|
| HTTPS | Passed | The site is available and responded with status 200. |
| Sitemap | Failed | The sitemap request returned status 404. |
| Server | Passed | The server is available and responded with status 200. |
| DNS | Passed | The domain resolved to an IP address. |
| Robots.txt | Passed | The file is available (status 200) with 4,481 disallow rules and no sitemap declared. |

**What the Robots.txt result means:** the check passes because the file exists and can be read. The 4,481 disallow rules are exactly the reason the application chose Technical Audit mode.

### Technical Audit Screenshots

![LinkedIn Audit Overview](docs/images/linkedin-audit-overview.png)

![LinkedIn Technical Metrics](docs/images/linkedin-technical-metrics.png)

## 7. PageSpeed Results for LinkedIn

PageSpeed analysis does not depend on crawling, so it still works in Technical Audit mode.

| Metric | Mobile | Desktop |
|---|---:|---|
| Performance Score | 81/100 | Not available in this run |
| Largest Contentful Paint (LCP) | 3,569 ms (Needs Improvement) | Not available in this run |
| Interaction to Next Paint (INP) | Not Available | Not available in this run |
| Cumulative Layout Shift (CLS) | 0.041 (Good) | Not available in this run |

The desktop analysis showed the message "PageSpeed analysis is temporarily unavailable" during this run. The application handled this by reporting it and continuing with the rest of the audit, instead of failing. This is useful evidence of graceful error handling when an external API does not respond.

## 8. AI-Generated Recommendations for LinkedIn

Even without crawling, Gemini produced recommendations from the technical results and the mobile PageSpeed data.

1. **Fix the missing XML sitemap:** publish a valid sitemap, because the sitemap request returned a 404 status. Search engines use a sitemap to discover and index pages efficiently.
2. **Improve mobile Largest Contentful Paint:** reduce LCP from 3,569 milliseconds to under 2,500 milliseconds so mobile visitors see the main content sooner.
3. **Boost the mobile performance score:** raise the Lighthouse performance score from 81 to 90 or higher by optimizing mobile site resources.

The recommendations focus on the failed sitemap check and the mobile performance results. Passed checks and the unavailable INP value were not treated as problems.

### AI Recommendations Screenshot

![LinkedIn AI Recommendations](docs/images/linkedin-ai-recommendations.png)

---

# Part 3: Comparing the Two Audits

| | GitHub (crawlable) | LinkedIn (non-crawlable) |
|---|---|---|
| Audit mode | SEO Audit | Technical Audit |
| Pages crawled | 10 | 0 (crawling not allowed) |
| What was evaluated | Five SEO metrics across 10 pages | Five technical checks on the site |
| Score | 20/100 (weighted SEO score) | 80/100 (technical checks passed) |
| PageSpeed | Mobile and desktop | Mobile only (desktop unavailable in this run) |
| AI recommendations | SEO and performance | Sitemap and mobile performance |

**What this shows:** the application adapts to the website. For an open site it gives a detailed page-by-page SEO report. For a closed site it does not break the site's rules. It reports what it can check responsibly and says clearly what it could not evaluate.

---

# Part 4: Testing and Verification

I verified the application through the following steps:

- Started the FastAPI application locally.
- Sent audit requests using `curl`.
- Ran an audit on GitHub and checked the returned JSON response.
- Verified the title and meta description measurements for all 10 crawled pages.
- Checked all 11 broken-link records and their source pages.
- Ran an audit on LinkedIn and confirmed the application selected Technical Audit mode.
- Checked LinkedIn's `robots.txt` to confirm it blocks generic crawlers.
- Verified mobile and desktop PageSpeed results.
- Checked that Gemini generated recommendations based on the audit findings.
- Ran the automated test suite using `pytest`.

These tests verify the implemented application behaviour. The GitHub and LinkedIn audit results in this document are from separate live audit runs.

## 9. Limitations Observed

During these audits, I observed a few limitations:

- Some websites may restrict automated crawling, which can affect the results returned by the crawler.
- HTTP 400 and 403 responses do not always indicate genuinely broken links.
- INP is not available through the current lab-based PageSpeed analysis.
- PageSpeed analysis can be temporarily unavailable, as it was for LinkedIn on desktop.
- Website performance results can vary depending on network conditions and the time of testing.
- The audit results represent the pages successfully crawled during a particular run, not necessarily every page on the website.
- The Technical Audit score and the SEO Audit score are calculated differently and are not directly comparable.

## 10. Conclusion

The application successfully audited two very different websites. For GitHub it produced an overall SEO score, individual metric results, page-by-page title and meta description measurements, broken-link findings, PageSpeed results and AI-generated recommendations. For LinkedIn it respected the site's crawling rules, switched to Technical Audit mode, and still returned technical checks, performance results and recommendations.

This demonstrates how the AI Marketing Intelligence Assistant combines website crawling, rule-based evaluation, performance analysis and Gemini AI, while treating a website's rules about automated access with respect.
