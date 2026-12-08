# AI Marketing Intelligence Assistant

## 1. Project Overview

The **AI Marketing Intelligence Assistant** is a web application that analyzes websites and helps identify areas that need improvement.

It checks important SEO factors, measures website performance using Google PageSpeed Insights, and uses Gemini AI to generate recommendations based on the audit results.

The application supports two audit modes:

- **SEO Audit:** Used when the website allows crawling. It analyzes website pages and evaluates five SEO metrics.
- **Technical Audit:** Used when normal crawling is not allowed. It performs the available technical checks without crawling the website.

The goal of this project is to bring website analysis and AI-powered suggestions together in one place.

## 2. Project Objectives

The main objectives of this project are:

- Understand how website crawling works.
- Identify common SEO issues automatically.
- Evaluate website performance on mobile and desktop.
- Generate useful recommendations using Gemini AI.
- Present audit results through a simple web interface.
- Understand how a frontend, backend, external APIs, and AI services work together.

## 3. Key Features

| Feature | Description |
|---|---|
| Website Analysis | Accepts a website URL and starts an audit. |
| Website Crawling | Visits accessible pages and extracts relevant information. |
| SEO Analysis | Evaluates five important SEO metrics. |
| Technical Audit | Performs supported technical checks when normal crawling is unavailable. |
| PageSpeed Analysis | Measures mobile and desktop performance using Google PageSpeed Insights. |
| AI Recommendations | Uses Gemini AI to suggest improvements based on audit results. |
| Audit Dashboard | Displays scores, results, and recommendations in the frontend. |

## 4. Technologies Used

The project uses the following technologies and services:

| Technology | Purpose | Documentation |
|---|---|---|
| Python | Main programming language | [Python Documentation](https://docs.python.org/3/) |
| FastAPI | Builds the backend API | [FastAPI Documentation](https://fastapi.tiangolo.com/) |
| HTML | Creates the frontend structure | [HTML Guide](https://developer.mozilla.org/en-US/docs/Web/HTML) |
| CSS | Styles the frontend | [CSS Guide](https://developer.mozilla.org/en-US/docs/Web/CSS) |
| JavaScript | Handles frontend interactions | [JavaScript Guide](https://developer.mozilla.org/en-US/docs/Web/JavaScript) |
| Beautiful Soup | Extracts information from HTML pages | [Beautiful Soup Documentation](https://www.crummy.com/software/BeautifulSoup/bs4/doc/) |
| Requests | Sends HTTP requests to websites and APIs | [Requests Documentation](https://requests.readthedocs.io/) |
| Google PageSpeed Insights | Measures website performance | [PageSpeed API Documentation](https://developers.google.com/speed/docs/insights/v5/get-started) |
| Gemini AI | Generates recommendations from audit results | [Gemini API Documentation](https://ai.google.dev/gemini-api/docs) |
| Pytest | Runs automated tests | [Pytest Documentation](https://docs.pytest.org/) |

## 5. System Architecture

The application follows a simple frontend-backend architecture.

The frontend accepts the website URL and sends it to the FastAPI backend. The backend performs the audit by using the crawler, SEO analysis modules, PageSpeed Insights API, and Gemini AI service.

The final results are sent back to the frontend and displayed to the user.

```mermaid
flowchart TB
    USER(["User"])
    UI["<b>Frontend</b><br/>URL form and results dashboard"]
    VAL["<b>URL validation</b><br/>rejects localhost and private IPs"]
    MODE{"<b>FastAPI backend</b><br/>Is crawling allowed?"}

    CR["<b>SEO Audit</b><br/>crawler visits up to 10 pages"]
    SM["<b>SEO Analysis</b><br/>5 metrics and weighted score"]
    TC["<b>Technical Audit</b><br/>HTTPS, sitemap, server, DNS, robots.txt"]
    PS["<b>PageSpeed Insights</b><br/>mobile and desktop"]

    ASM["<b>FastAPI backend</b><br/>combines the results"]
    LLM["<b>Gemini AI</b><br/>writes recommendations<br/>never changes scores"]
    OUT["<b>Audit Results</b><br/>scores, metrics, performance, advice"]

    USER --> UI
    UI -->|"audit request"| VAL
    VAL --> MODE
    MODE -->|"yes"| CR
    CR --> SM
    MODE -->|"no"| TC
    MODE -->|"both modes"| PS
    SM --> ASM
    TC --> ASM
    PS --> ASM
    ASM --> LLM
    LLM --> OUT
    OUT -->|"shown to user"| UI

    classDef front fill:#dbeafe,stroke:#2563eb,stroke-width:2px,color:#0f172a;
    classDef rule fill:#fef3c7,stroke:#d97706,stroke-width:2px,color:#0f172a;
    classDef core fill:#d1fae5,stroke:#059669,stroke-width:2px,color:#0f172a;
    classDef audit fill:#e5e7eb,stroke:#4b5563,stroke-width:2px,color:#0f172a;
    classDef ext fill:#ffedd5,stroke:#ea580c,stroke-width:2px,color:#0f172a;
    classDef ai fill:#e0e7ff,stroke:#4f46e5,stroke-width:2px,color:#0f172a;
    class UI,OUT front;
    class VAL rule;
    class MODE,ASM core;
    class CR,SM,TC audit;
    class PS ext;
    class LLM ai;
    style USER fill:#f1f5f9,stroke:#64748b,color:#0f172a
```

## 6. Project Folder Structure

The project is organized into separate folders so that each part has a clear responsibility.

```text
ai-marketing-intelligence/
│
├── app/
│   ├── __init__.py
│   ├── main.py
│   ├── crawler.py
│   ├── seo_metrics.py
│   ├── pagespeed.py
│   ├── llm_recommendations.py
│   └── validation.py
│
├── frontend/
│   ├── index.html
│   └── static/
│       ├── style.css
│       └── script.js
│
├── tests/
│   ├── conftest.py
│   ├── test_main.py
│   ├── test_llm_recommendations.py
│   ├── test_link_checking.py
│   ├── test_scoring_and_validation.py
│   ├── test_evidence.py
│   └── test_api_validation.py
│
├── .env
├── .gitignore
├── requirements.txt
├── AI_USAGE.md
├── DECISIONS.md
├── RESULTS.md
└── README.md
```

### What each part does

- **app/main.py:** Main application file. It defines the FastAPI application and handles audit requests.
- **app/crawler.py:** Visits accessible website pages and extracts website information.
- **app/seo_metrics.py:** Evaluates SEO metrics and calculates the overall SEO score.
- **app/validation.py:** Rejects URLs that point to localhost or private network addresses before any request is made.
- **app/pagespeed.py:** Communicates with the Google PageSpeed Insights API and processes performance results.
- **app/llm_recommendations.py:** Sends audit information to Gemini AI and processes its recommendations.
- **frontend/:** Contains the HTML, CSS, and JavaScript files used to build the user interface.
- **tests/:** Contains automated tests for the backend, link checking, scoring, URL validation, and AI recommendation functionality.
- **.env:** Stores API keys and other environment variables. This file should not be committed to Git.
- **requirements.txt:** Lists the Python packages required to run the project.

## 7. How the Application Works

The application starts when a user enters a website URL in the frontend.

The frontend sends the URL to the backend through an API request. The backend checks whether normal website crawling is allowed and selects the appropriate audit mode.

After the audit, the application collects available performance information, generates AI recommendations, and returns the results to the frontend.

### 7.1 Two Audit Modes

The application supports two different audit modes because not every website allows automated crawling.

![Two Audit Modes in AI Marketing Intelligence](docs/images/two-audit-modes.png)

**SEO Audit — Crawling Allowed**

When the website allows crawling:

1. The crawler visits accessible website pages.
2. It extracts information such as page titles, meta descriptions, headings, links, and structured data.
3. The SEO module evaluates five SEO metrics.
4. The application calculates an overall SEO score.

**Technical Audit — Crawling Not Allowed**

When normal crawling is not allowed:

1. The application does not perform the normal website crawling process.
2. It performs the supported technical checks.
3. It reports the available technical results.
4. SEO metrics that cannot be evaluated are reported accordingly.

Both audit modes can use PageSpeed Insights for mobile and desktop performance analysis and Gemini AI for recommendations based on the available results.

## 8. Website Crawling and SEO Analysis

### What is website crawling?

Website crawling is the process of visiting web pages and collecting information from them.

Search engines use crawlers to discover and understand website content. In this project, the crawler is used to collect information required for SEO analysis.

The crawler extracts information such as:

- Page title
- Meta description
- Heading tags
- Internal and external links
- Structured data

The extracted information is passed to the SEO analysis module.

### SEO Metrics

The application evaluates five SEO metrics.

| Metric | What it checks |
|---|---|
| Title and Description | Checks whether pages have appropriate title tags and meta descriptions. |
| Broken Internal Links | Checks whether internal links point to unavailable pages. Every error is confirmed with a second request before it is reported. |
| Indexability | Checks signals such as robots.txt, noindex directives, and canonical tags. |
| Heading Structure | Checks the structure and use of heading tags. |
| Structured Data | Checks whether structured data is present. |

Each metric produces an evaluation result.

Each metric gets two results:

- **Status:** `passed` only if every crawled page passes (strict).
- **Score (0-100):** the percentage of pages that pass. For broken links it is 100 minus the percentage of unique internal links that are broken.

The **overall SEO score** is the weighted average of the five metric scores. The weights are my own judgement because the assignment gives no formula:

| Metric | Weight |
| --- | ---: |
| Title and Description | 25 |
| Broken Internal Links | 25 |
| Indexability | 20 |
| Heading Structure | 15 |
| Structured Data | 15 |

The score is calculated by the application's code. Gemini never produces or changes any number. The score is separate from the PageSpeed performance score.

In technical audit mode (when crawling is not allowed) the score is simply the share of technical checks that passed, and the response marks this with `"method": "pass_count"`.

## 9. PageSpeed Analysis and Core Web Vitals

A website can have good SEO information but still provide a poor experience if it loads slowly.

To evaluate website performance, the application uses the **Google PageSpeed Insights API**.

It sends separate requests for:

- Mobile performance
- Desktop performance

The API provides Lighthouse performance information and relevant loading metrics.

### Performance Metrics

| Metric | Meaning | Good | Needs Improvement | Poor |
|---|---|---:|---:|---:|
| LCP | Measures how quickly the largest visible content element loads. | ≤ 2.5s | > 2.5s to 4s | > 4s |
| INP | Measures how quickly a page responds to user interactions. | ≤ 200ms | > 200ms to 500ms | > 500ms |
| CLS | Measures unexpected layout movement while a page loads. | ≤ 0.1 | > 0.1 to 0.25 | > 0.25 |

**Note:** INP is reported as unavailable in the current implementation because the lab data used by this project does not provide a real-user INP measurement. The application does not treat an unavailable INP value as a failed metric.

The PageSpeed performance score and the SEO score are displayed separately.

More information: [Understanding Core Web Vitals](https://web.dev/articles/vitals).

## 10. AI-Powered Recommendations

The project uses **Google Gemini AI** to generate recommendations based on the audit results.

The backend sends the available SEO results, audit mode, and PageSpeed information to Gemini. For an SEO audit it also sends the facts measured by the crawler for the pages that failed (for example, title lengths), so the recommendations can name real pages. Gemini is asked for a short list of at most five actions.

The AI is instructed to focus on actual problems instead of generating unnecessary suggestions.

For example:

- Failed SEO metrics can receive improvement suggestions.
- Poor performance results can receive performance suggestions.
- Passed metrics are not treated as problems.
- Unavailable metrics are not treated as failures.

The recommendations help users understand what needs attention and what they can improve.

The AI generates suggestions, but it does not change the audit scores.

## 11. Frontend

The frontend provides a simple interface for interacting with the application.

It is built using HTML, CSS, and JavaScript.

The user can:

1. Enter a website URL.
2. Start the audit.
3. View the audit mode and SEO results, including a table of title and description lengths for every crawled page.
4. Check mobile and desktop performance.
5. Read the AI-generated recommendations.

JavaScript communicates with the FastAPI backend and updates the page with the returned results.

## 12. Installation and Setup

Follow these steps to run the project locally.

### Step 1: Clone the repository

```bash
git clone https://github.com/NavyaMaragoni/ai-marketing-intelligence.git
```

### Step 2: Open the project directory

```bash
cd ai-marketing-intelligence
```

### Step 3: Create a virtual environment

```bash
python3 -m venv venv
```

### Step 4: Activate the virtual environment

```bash
source venv/bin/activate
```

### Step 5: Install the required packages

```bash
pip install -r requirements.txt
```

### Step 6: Configure API keys

Create a `.env` file in the project's root directory.

Add your API keys:

```env
GEMINI_API_KEY=your_gemini_api_key
PAGESPEED_API_KEY=your_pagespeed_api_key
```

You can obtain the required keys from:

- [Google AI Studio — Gemini API](https://aistudio.google.com/apikey)
- [Google Cloud Console](https://console.cloud.google.com/)

Keep your API keys private. Do not upload the `.env` file to GitHub.

## 13. How to Run the Application

Make sure the virtual environment is activated.

Start the FastAPI server using:

```bash
uvicorn app.main:app --reload
```

Once the server starts, open the following address in your browser:

**Application:** http://127.0.0.1:8000

**API Documentation:** http://127.0.0.1:8000/docs

Enter a website URL in the application to start an audit.

## 14. How to Run Tests

The project uses Pytest for automated testing.

Run the following command from the project root directory:

```bash
python -m pytest -v
```

The tests cover important application functionality, including API behaviour and AI recommendation generation.

At the time of writing, all **59 tests pass**. The tests never call the real PageSpeed or Gemini APIs (see `tests/conftest.py`).

## 15. Sample Audit Results

The application was tested using `https://example.com`.

The following is an example of the results from one test run. Actual results may vary depending on the website and API response.

| Result | Example Output |
|---|---|
| Audit Mode | SEO Audit |
| Pages Crawled | 1 |
| SEO Score             | Varies by run (see RESULTS.md for the GitHub audit) |
| Broken Internal Links | Passed |
| Mobile Performance | 100 |
| Desktop Performance | 100 |
| LCP | Good on mobile and desktop |
| CLS | Good on mobile and desktop |
| INP | Not available |

Gemini generated recommendations for the SEO metrics that failed and did not treat the unavailable INP value as a failure.

## 16. Limitations and Future Improvements

Known limits of the current version:

- Only the first 10 pages are crawled, so the results describe a sample of the website.
- The crawler reads raw HTML and does not run JavaScript.
- Some websites return 400 or 403 to automated requests. Each failing link is confirmed with a normal GET request, but a site that blocks bots can still be reported as having broken links.
- URLs that point to `localhost` or private IP addresses are rejected. Public domain names that resolve to private addresses are not checked.

The current version provides basic website crawling, SEO analysis, performance measurement, and AI recommendations. There are still areas where the project can be improved.

Possible future improvements include:

- Improving crawler support for websites with JavaScript-rendered content.
- Adding more SEO checks.
- Improving handling of websites that block automated requests.
- Adding historical audit reports to compare website performance over time.
- Providing more detailed explanations for each SEO issue.
- Improving the dashboard with visual reports and charts.

## 17. Conclusion

The AI Marketing Intelligence Assistant brings website crawling, SEO analysis, performance measurement, and AI-powered recommendations into one application.

Building this project provided practical experience with Python, FastAPI, web scraping, external API integration, frontend development, automated testing, and Git.

It also demonstrates how different technologies can work together to solve a real-world website analysis problem.
