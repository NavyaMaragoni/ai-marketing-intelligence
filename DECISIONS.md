# DECISIONS.md

# Project Decisions and Assumptions

## 1. Assumptions Made and Why

The assignment defined the main objective and two mandatory SEO metrics, but some implementation details were left to my judgement. I made the following assumptions:

1. **Crawling restrictions should not stop the entire audit.** The assignment expects the application to crawl a product website, but it does not explain how to handle websites that restrict automated access. I decided to introduce two audit modes: an SEO audit when crawling is allowed and a technical audit when normal crawling is not possible. This allows the application to provide useful findings instead of failing completely.

2. **Unavailable metrics should not automatically be treated as failures.** I assumed that a metric should only be evaluated when sufficient information is available. This prevents websites with restricted access or missing data from receiving misleading results.

3. **The overall SEO score should be calculated by the application, not the LLM.** The assignment explicitly requires metric values and the overall score to come from the crawler. Therefore, I kept metric evaluation and score calculation separate from AI-generated recommendations.

4. **Performance analysis can provide additional value to marketers.** Although PageSpeed analysis was not one of the five required SEO metrics, I decided to include mobile and desktop performance results to provide additional technical insights.

## 2. Unclear or Missing Requirements and How I Resolved Them

- **The three additional SEO metrics:** The assignment allowed me to choose these based on their importance to a marketing team. I selected Indexability, Heading Structure, and Structured Data because they provide useful information about search engine accessibility, content organization, and structured information.

- **Overall SEO score calculation:** The assignment required a score but did not prescribe a calculation formula. I implemented a score based on the five evaluated SEO metrics, keeping the calculation within the application rather than allowing the LLM to generate it.

- **Websites that restrict crawling:** The assignment did not specify an alternative approach for these websites. I proposed a separate technical audit mode that performs supported checks without normal page crawling.

- **AI recommendation behaviour:** The assignment required a short, prioritised action list but did not define how the LLM should handle passed or unavailable metrics. I refined the recommendation logic to focus on failed SEO metrics and genuine performance problems.

## 3. Three Decisions I Would Revisit

1. **The SEO metrics selected:** I chose Indexability, Heading Structure, and Structured Data as the three additional metrics. With more time, I would evaluate whether other marketing-focused signals, such as image optimization or internal linking quality, would provide greater value.

2. **The scoring approach:** I used the five evaluated SEO metrics to calculate the overall score. I would revisit the scoring formula to explore whether different metrics should carry different weights based on their importance to search visibility and business outcomes.

3. **The crawling and performance approach:** I would improve crawler reliability when websites have access restrictions and investigate additional ways to collect real-user performance data, particularly INP, which is not available from the current lab analysis.
