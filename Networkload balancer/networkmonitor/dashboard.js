const socket = new WebSocket("ws://localhost:8765");

socket.onmessage = function(event) {
    const data = JSON.parse(event.data);
    if (data.traffic) {
        updateTrafficTable(data.traffic);
    }
};

socket.onopen = function() {
    console.log("✅ Connected to WebSocket server");
};

socket.onerror = function(error) {
    console.error("❌ WebSocket Error:", error);
};

socket.onclose = function() {
    console.warn("⚠️ WebSocket Disconnected, attempting reconnect...");
    setTimeout(() => location.reload(), 5000);
};

function updateTrafficTable(traffic) {
    const table = document.getElementById("packet-table");
    table.innerHTML = ""; 

    traffic.forEach(packet => {
        const row = document.createElement("tr");
        row.innerHTML = `
            <td>${packet.timestamp}</td>
            <td>${packet.src_ip}</td>
            <td>${packet.dest_ip}</td>
            <td>${packet.protocol}</td>
            <td>${packet.payload}</td>
        `;
        table.appendChild(row);
    });
}
