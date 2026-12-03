# Project Results – AI Marketing Intelligence Assistant

## 1. Website Selected

**Website:** GitHub
**URL:** https://github.com

### Why I Chose GitHub

I chose GitHub because it is a widely used platform for software development and collaboration. It provides products and services such as GitHub Repositories, GitHub Actions, and GitHub Copilot.

It is a useful example for this project because its website contains different types of content and links. Auditing it demonstrates how the application evaluates SEO factors and website performance on a real product website.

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

## 5. Testing and Verification

I verified the application through the following steps:

- Started the FastAPI application locally.
- Sent audit requests using `curl`.
- Ran an audit on GitHub and checked the returned JSON response.
- Verified the title and meta description measurements for all 10 crawled pages.
- Checked all 11 broken-link records and their source pages.
- Verified mobile and desktop PageSpeed results.
- Checked that Gemini generated recommendations based on the audit findings.
- Ran the automated test suite using `pytest`.

**Automated test result: 33 tests passed.**

These tests verify the implemented application behaviour. The GitHub audit results in this document are from a separate live audit run.

## 6. Limitations Observed

During this audit, I observed a few limitations:

- Some websites may restrict automated crawling, which can affect the results returned by the crawler.
- HTTP 400 and 403 responses do not always indicate genuinely broken links.
- INP is not available through the current lab-based PageSpeed analysis.
- Website performance results can vary depending on network conditions and the time of testing.
- The audit results represent the pages successfully crawled during this particular run, not necessarily every page on the website.

## 7. Conclusion

The application successfully completed an SEO audit of GitHub and produced an overall SEO score, individual SEO metric results, page-by-page title and meta description measurements, broken-link findings, mobile and desktop PageSpeed results, and AI-generated recommendations.

This demonstrates how the AI Marketing Intelligence Assistant combines website crawling, rule-based SEO evaluation, performance analysis, and Gemini AI to help users identify potential website improvement areas.
