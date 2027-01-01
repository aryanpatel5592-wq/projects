const byId = (id) => document.getElementById(id);

async function loadDashboard() {
    const records = byId("totalRecords");
    const classes = byId("totalClasses");
    const distribution = byId("distribution");

    try {
        const response = await fetch("/api/dashboard");
        const data = await response.json();
        if (!response.ok) throw new Error(data.error || "Dashboard could not load.");

        records.textContent = Number(data.total_records).toLocaleString();
        classes.textContent = data.total_classes;
        distribution.replaceChildren();

        const entries = Object.entries(data.distribution || {});
        if (!entries.length) {
            distribution.textContent = "No class distribution data is available.";
            return;
        }

        const maximum = Math.max(...entries.map(([, count]) => Number(count)), 1);
        entries.forEach(([name, count]) => {
            const row = document.createElement("div");
            row.className = "distribution-row";

            const heading = document.createElement("div");
            heading.className = "distribution-label";
            const label = document.createElement("span");
            label.textContent = name;
            const value = document.createElement("span");
            value.textContent = Number(count).toLocaleString();
            heading.append(label, value);

            const track = document.createElement("div");
            track.className = "progress";
            const fill = document.createElement("div");
            fill.className = "progress-fill";
            fill.style.width = `${(Number(count) / maximum) * 100}%`;
            track.appendChild(fill);
            row.append(heading, track);
            distribution.appendChild(row);
        });
    } catch (error) {
        distribution.textContent = error.message;
        records.textContent = "—";
        classes.textContent = "—";
    }
}

async function predictRainfall() {
    const button = byId("predictBtn");
    const errorBox = byId("errorMessage");
    const resultBox = byId("resultBox");
    const summary = byId("summary");
    const probabilityBox = byId("probabilityBox");

    errorBox.textContent = "";
    resultBox.hidden = true;
    summary.hidden = true;
    probabilityBox.hidden = true;

    const rawValues = ["rainfall", "humidity", "temperature"].map(id => byId(id).value.trim());
    if (rawValues.some(value => value === "")) {
        errorBox.textContent = "Please fill in all three weather measurements.";
        return;
    }

    const [rainfall, humidity, temperature] = rawValues.map(Number);
    if (![rainfall, humidity, temperature].every(Number.isFinite)) {
        errorBox.textContent = "Please enter valid numerical values.";
        return;
    }

    button.disabled = true;
    const oldButtonText = button.textContent;
    button.textContent = "Analyzing…";

    try {
        const response = await fetch("/api/predict", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ rainfall, humidity, temperature })
        });
        const data = await response.json();
        if (!response.ok) throw new Error(data.error || "Prediction failed.");

        byId("predictionResult").textContent = data.prediction;
        byId("resultDescription").textContent =
            "Predicted class from the trained Random Forest model.";
        const label = String(data.prediction).toLowerCase();
        byId("resultEmoji").textContent =
            label.includes("heavy") ? "🌧️" :
            label.includes("moderate") ? "🌦️" : "🌤️";
        resultBox.hidden = false;

        byId("rainSummary").textContent = `Rainfall: ${data.rainfall} mm`;
        byId("humiditySummary").textContent = `Humidity: ${data.humidity}%`;
        byId("tempSummary").textContent = `Temperature: ${data.temperature} °C`;
        summary.hidden = false;

        const probabilities = data.probabilities || {};
        const list = byId("probabilityList");
        list.replaceChildren();

        Object.entries(probabilities).forEach(([name, probability]) => {
            const row = document.createElement("div");
            row.className = "probability-row";
            const heading = document.createElement("div");
            heading.className = "probability-label";
            const labelNode = document.createElement("span");
            labelNode.textContent = name;
            const valueNode = document.createElement("span");
            valueNode.textContent = `${Number(probability).toFixed(2)}%`;
            heading.append(labelNode, valueNode);

            const track = document.createElement("div");
            track.className = "progress";
            const fill = document.createElement("div");
            fill.className = "progress-fill";
            fill.style.width = `${Math.max(0, Math.min(100, Number(probability)))}%`;
            track.appendChild(fill);
            row.append(heading, track);
            list.appendChild(row);
        });
        probabilityBox.hidden = Object.keys(probabilities).length === 0;
    } catch (error) {
        errorBox.textContent = error.message;
    } finally {
        button.disabled = false;
        button.textContent = oldButtonText;
    }
}

document.addEventListener("DOMContentLoaded", loadDashboard);
