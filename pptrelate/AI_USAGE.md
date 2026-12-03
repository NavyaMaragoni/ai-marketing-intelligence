# AI Usage

## AI Tools Used

I used **ChatGPT** as a development assistant throughout this project. It helped me understand technical concepts, plan the application structure, write and review code, investigate errors, prepare test cases, and document the project.

I also integrated **Google Gemini** into the application to generate SEO and website performance improvement recommendations based on audit results.

AI tools assisted me during development, but I did not accept every suggestion blindly. I asked questions, suggested changes, tested implementations, and made decisions about how the application should work.

## Where AI Made Mistakes or Gave Poor Suggestions

**1. Recommendations for SEO metrics**

Initially, the AI recommendation logic did not sufficiently distinguish between failed, passed, and unevaluated SEO metrics. This could result in recommendations for issues that did not actually need attention.

I noticed this while comparing the generated recommendations with the actual audit results. I helped refine the prompt and logic so that recommendations focus only on failed SEO metrics and genuine performance problems. Passed, unavailable, and unevaluated metrics should not be treated as issues.

**2. Designing the two audit modes**

The initial audit approach did not sufficiently account for websites that restrict automated crawling. I suggested separating the application into two audit modes instead of trying to perform the same checks on every website.

For websites that allow crawling, the application performs a normal SEO audit using five SEO metrics. For websites that restrict crawling, it performs separate technical checks that do not depend on normal page crawling.

I also helped decide which metrics should be included in the normal SEO audit. This changed the audit design and made the application more practical for different websites.

**3. Handling restricted website responses**

During testing, GitHub returned HTTP 400/403 responses, while Google and `example.com` worked. We investigated these responses rather than automatically treating access restrictions as proof of a broken website. This helped us avoid confusing crawler limitations with genuine website problems.

## Work I Verified Myself

I personally ran API requests using `curl`, executed the automated test suite using `pytest`, checked actual audit responses, and compared Gemini recommendations with the audit results.

I also reviewed code changes and Git commits before accepting them. These checks helped me confirm that the features worked as expected instead of relying only on AI-generated code or explanations.

## What I Would Improve With One More Day

With one additional day, I would focus on making the application more reliable and useful in real-world situations. I would improve the crawler to handle websites with different access restrictions and unexpected responses more gracefully. I would also expand the test suite to cover more edge cases and ensure that both audit modes produce accurate results. Finally, I would improve the audit report with clearer explanations, better visual presentation, and more actionable recommendations so users can easily understand what needs attention and how to fix it.
