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
            throw new Error(
                data.detail || "Unable to analyze this website."
            );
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
