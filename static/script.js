async function loadDashboard() {
    const records = document.getElementById("totalRecords");
    const classes = document.getElementById("totalClasses");
    const distribution = document.getElementById("distribution");
    try {
        const response = await fetch("/api/dashboard");
        const data = await response.json();
        if (!response.ok) throw new Error(data.error || "Dashboard could not load.");
        records.textContent = data.total_records;
        classes.textContent = data.total_classes;
        distribution.innerHTML = "";
        const entries = Object.entries(data.distribution || {});
        if (!entries.length) {
            distribution.textContent = "No distribution data available.";
            return;
        }
        const max = Math.max(...entries.map(([, count]) => Number(count)), 1);
        entries.forEach(([label, count]) => {
            const row = document.createElement("div");
            row.className = "distribution-row";
            const heading = document.createElement("div");
            heading.className = "distribution-label";
            const name = document.createElement("span");
            name.textContent = label;
            const value = document.createElement("span");
            value.textContent = count;
            heading.append(name, value);
            const track = document.createElement("div");
            track.className = "progress";
            const fill = document.createElement("div");
            fill.className = "progress-fill";
            fill.style.width = (Number(count) / max * 100) + "%";
            track.appendChild(fill);
            row.append(heading, track);
            distribution.appendChild(row);
        });
    } catch (error) {
        distribution.textContent = error.message;
    }
}

async function predictRainfall() {
    const button = document.getElementById("predictBtn");
    const errorBox = document.getElementById("errorMessage");
    const resultBox = document.getElementById("resultBox");
    const summary = document.getElementById("summary");
    const probabilityBox = document.getElementById("probabilityBox");
    errorBox.textContent = "";
    resultBox.hidden = true;
    summary.hidden = true;
    probabilityBox.hidden = true;

    const rainfall = Number(document.getElementById("rainfall").value);
    const humidity = Number(document.getElementById("humidity").value);
    const temperature = Number(document.getElementById("temperature").value);
    if (![rainfall, humidity, temperature].every(Number.isFinite)) {
        errorBox.textContent = "Please enter valid numerical values.";
        return;
    }

    button.disabled = true;
    button.textContent = "Analyzing...";
    try {
        const response = await fetch("/api/predict", {
            method: "POST",
            headers: {"Content-Type": "application/json"},
            body: JSON.stringify({rainfall, humidity, temperature})
        });
        const data = await response.json();
        if (!response.ok) throw new Error(data.error || "Prediction failed.");

        document.getElementById("predictionResult").textContent = data.prediction;
        document.getElementById("resultDescription").textContent =
            "The model classified the supplied weather measurements.";
        const label = String(data.prediction).toLowerCase();
        document.getElementById("resultEmoji").textContent =
            label.includes("heavy") ? "🌧️" : label.includes("moderate") ? "🌦️" : "🌤️";
        resultBox.hidden = false;

        document.getElementById("rainSummary").textContent = "Rainfall: " + data.rainfall + " mm";
        document.getElementById("humiditySummary").textContent = "Humidity: " + data.humidity + "%";
        document.getElementById("tempSummary").textContent = "Temperature: " + data.temperature + "°C";
        summary.hidden = false;

        const probabilities = data.probabilities || {};
        const list = document.getElementById("probabilityList");
        list.innerHTML = "";
        Object.entries(probabilities).forEach(([name, probability]) => {
            const row = document.createElement("div");
            row.className = "probability-row";
            const heading = document.createElement("div");
            heading.className = "probability-label";
            const labelNode = document.createElement("span");
            labelNode.textContent = name;
            const valueNode = document.createElement("span");
            valueNode.textContent = probability + "%";
            heading.append(labelNode, valueNode);
            const track = document.createElement("div");
            track.className = "progress";
            const fill = document.createElement("div");
            fill.className = "progress-fill";
            fill.style.width = Math.max(0, Math.min(100, Number(probability))) + "%";
            track.appendChild(fill);
            row.append(heading, track);
            list.appendChild(row);
        });
        probabilityBox.hidden = Object.keys(probabilities).length === 0;
    } catch (error) {
        errorBox.textContent = error.message;
    } finally {
        button.disabled = false;
        button.textContent = "🚀 Analyze Rainfall";
    }
}

document.addEventListener("DOMContentLoaded", loadDashboard);
