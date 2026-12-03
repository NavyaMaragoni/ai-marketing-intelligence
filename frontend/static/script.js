const auditForm = document.getElementById("audit-form");
const websiteInput = document.getElementById("website-url");
const analyzeButton = document.getElementById("analyze-button");

const loadingMessage = document.getElementById("loading-message");
const errorMessage = document.getElementById("error-message");
const resultsSection = document.getElementById("results-section");

const overallScore = document.getElementById("overall-score");
const auditMode = document.getElementById("audit-mode");
const metricsList = document.getElementById("metrics-list");

const recommendationsStatus = document.getElementById(
    "recommendations-status"
);
const recommendationsContent = document.getElementById(
    "recommendations-content"
);


function formatMetricName(name) {
    return name
        .replaceAll("_", " ")
        .replace(/\b\w/g, letter => letter.toUpperCase());
}


function getMetricDetails(metric) {
    if (typeof metric !== "object" || metric === null) {
        return String(metric);
    }

    return Object.entries(metric)
        .filter(([key]) => key !== "status")
        .map(([key, value]) => {
            const formattedKey = formatMetricName(key);

            if (typeof value === "object" && value !== null) {
                return `${formattedKey}: ${JSON.stringify(value)}`;
            }

            return `${formattedKey}: ${value}`;
        })
        .join("\n");
}


function displayMetrics(metrics) {
    metricsList.replaceChildren();

    Object.entries(metrics || {}).forEach(([name, metric]) => {
        const status = metric?.status || "not_evaluated";

        const card = document.createElement("div");
        card.className = "metric-card";

        const heading = document.createElement("h4");
        heading.textContent = formatMetricName(name);

        const statusElement = document.createElement("p");
        statusElement.className = `metric-status status-${status}`;
        statusElement.textContent = status.replaceAll("_", " ");

        card.append(heading, statusElement);

        const details = getMetricDetails(metric);

        if (details) {
            const detailsElement = document.createElement("p");
            detailsElement.className = "metric-details";
            detailsElement.textContent = details;
            card.appendChild(detailsElement);
        }

        metricsList.appendChild(card);
    });
}
function displayPageSpeed(data) {
    const mobileContainer = document.getElementById("mobile-pagespeed");
    const desktopContainer = document.getElementById("desktop-pagespeed");

    mobileContainer.replaceChildren();
    desktopContainer.replaceChildren();

    function createCard(strategy, results) {
        const card = document.createElement("div");
        card.className = "pagespeed-card";

        const heading = document.createElement("h4");
        heading.textContent = `${strategy} Performance`;

        card.appendChild(heading);

        if (results.status === "unavailable") {
            const message = document.createElement("p");
            message.textContent = results.message || "Performance data unavailable.";
            card.appendChild(message);
            return card;
        }

        const score = document.createElement("p");
        score.className = "pagespeed-score";
        score.textContent = results.performance_score !== null
            ? `${results.performance_score}/100`
            : "Not available";

        card.appendChild(score);

        const measurements = [
            {
                name: "LCP",
                value: results.lcp?.value_ms,
                unit: "ms",
                status: results.lcp?.status
            },
            {
                name: "INP",
                value: results.inp?.value_ms,
                unit: "ms",
                status: results.inp?.status
            },
            {
                name: "CLS",
                value: results.cls?.value,
                unit: "",
                status: results.cls?.status
            }
        ];

        measurements.forEach(metric => {
            const item = document.createElement("div");
            item.className = "pagespeed-metric";

            const label = document.createElement("strong");
            label.textContent = metric.name;

            const value = document.createElement("p");
            value.textContent = metric.value !== null &&
                metric.value !== undefined
                ? `${metric.value} ${metric.unit}`
                : "Not available";

            const status = document.createElement("p");
            const statusValue = metric.status || "not_available";
            status.className = `pagespeed-status status-${statusValue}`;
            status.textContent = statusValue.replaceAll("_", " ");

            item.append(label, value, status);
            card.appendChild(item);
        });

        return card;
    }

    ["mobile", "desktop"].forEach(strategy => {
        const results = data?.[strategy];

        const container = strategy === "mobile"
            ? mobileContainer
            : desktopContainer;

        if (results) {
            container.appendChild(createCard(strategy, results));
        }
    });
}

function displayPagesTable(pages) {
    const container = document.getElementById("pages-container");
    const body = document.querySelector("#pages-table tbody");
    body.replaceChildren();

    const rows = (pages || []).filter(page => page.seo_analysis);
    container.hidden = rows.length === 0;

    rows.forEach(page => {
        const title = page.seo_analysis.title;
        const description = page.seo_analysis.meta_description;
        const passed = title.passed && description.passed;

        const row = document.createElement("tr");
        [
            page.url,
            title.length,
            description.length,
            passed ? "Passed" : "Failed"
        ].forEach(value => {
            const cell = document.createElement("td");
            cell.textContent = value;
            row.appendChild(cell);
        });
        row.lastChild.className = passed ? "status-passed" : "status-failed";
        body.appendChild(row);
    });
}


function displayResults(data) {
    resultsSection.hidden = false;

    const score = data.overall_score;

    if (score && typeof score === "object") {
        overallScore.textContent =
            score.score !== undefined ? `${score.score}/100` : "Not available";
    } else if (score !== undefined && score !== null) {
        overallScore.textContent = `${score}/100`;
    } else {
        overallScore.textContent = "Not available";
    }

    auditMode.textContent = `Audit type: ${
        formatMetricName(data.audit_mode || "unknown")
    }`;

    displayMetrics(data.metrics);
    displayPagesTable(data.pages);
    displayPageSpeed(data.pagespeed);
    const recommendations = data.recommendations || {};

    recommendationsStatus.textContent =
        recommendations.status || "Status unavailable";

    recommendationsContent.textContent =
        recommendations.content || "No recommendations available.";
}


auditForm.addEventListener("submit", async (event) => {
    event.preventDefault();

    const url = websiteInput.value.trim();

    errorMessage.hidden = true;
    errorMessage.textContent = "";
    resultsSection.hidden = true;

    loadingMessage.hidden = false;
    analyzeButton.disabled = true;
    analyzeButton.textContent = "Analyzing...";

    try {
        const response = await fetch("/audit", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({ url: url })
        });

        const data = await response.json();

        if (!response.ok) {
            const detail = Array.isArray(data.detail)
                ? data.detail.map(item => item.msg).join(" ")
                : data.detail;

            throw new Error(detail || "Unable to analyze this website.");
        }

        displayResults(data);

    } catch (error) {
        errorMessage.textContent = error.message ||
            "Something went wrong. Please try again.";
        errorMessage.hidden = false;

    } finally {
        loadingMessage.hidden = true;
        analyzeButton.disabled = false;
        analyzeButton.textContent = "Analyze Website";
    }
});
