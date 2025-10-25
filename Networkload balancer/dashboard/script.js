let ws;

// Function to update network traffic table
function updateTrafficTable(data) {
    const table = document.querySelector("#traffic-table tbody");
    table.innerHTML = ""; // Clear previous data

    data.forEach((packet) => {
        const row = table.insertRow();
        row.innerHTML = `
            <td>${packet.timestamp}</td>
            <td>${packet.src_ip}</td>
            <td>${packet.dest_ip}</td>
            <td>${packet.protocol}</td>
            <td>${packet.payload}</td>
        `;
    });
}

// Function to update alerts table
function updateAlertsTable(data) {
    const table = document.querySelector("#alert-table tbody");
    table.innerHTML = ""; // Clear previous data

    data.forEach((alert) => {
        const row = table.insertRow();
        row.innerHTML = `
            <td>${alert.timestamp}</td>
            <td>${alert.type}</td>
            <td>${alert.src_ip}</td>
            <td>${alert.dest_ip}</td>
        `;
    });
}

// WebSocket Setup for Live Updates
function setupWebSocket() {
    ws = new WebSocket("ws://localhost:8765");

    ws.onopen = () => console.log("WebSocket connected ✅");
    ws.onmessage = (event) => {
        try {
            const data = JSON.parse(event.data);
            if (data.traffic) updateTrafficTable(data.traffic);
            if (data.alerts) updateAlertsTable(data.alerts);
        } catch (error) {
            console.error("Error parsing WebSocket data:", error);
        }
    };

    ws.onerror = (error) => console.error("WebSocket error:", error);
    ws.onclose = () => {
        console.warn("WebSocket closed, retrying in 5s...");
        setTimeout(setupWebSocket, 5000);
    };
}

// Fallback: Fetch updates if WebSocket fails
async function fetchUpdates() {
    try {
        const trafficResponse = await fetch("/traffic");
        const trafficData = await trafficResponse.json();
        updateTrafficTable(trafficData);

        const alertResponse = await fetch("/alerts");
        const alertData = await alertResponse.json();
        updateAlertsTable(alertData);
    } catch (error) {
        console.error("Error fetching data:", error);
    }
}

// Initialize WebSocket & Fallback Polling
setupWebSocket();
setInterval(fetchUpdates, 5000); // Fallback every 5s if WebSocket fails
