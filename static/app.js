const video = document.getElementById("video");
const canvas = document.getElementById("canvas");
const output = document.getElementById("output");
const statusText = document.getElementById("status");

const wsProtocol = location.protocol === "https:" ? "wss" : "ws";
const ws = new WebSocket(`${wsProtocol}://${location.host}/ws`);

ws.onopen = () => {
    statusText.innerText = "✅ WebSocket Connected";
};

ws.onclose = () => {
    statusText.innerText = "❌ WebSocket Closed";
};

ws.onerror = () => {
    statusText.innerText = "⚠️ WebSocket Error";
};

ws.onmessage = (event) => {
    output.src = "data:image/jpeg;base64," + event.data;
};

navigator.mediaDevices.getUserMedia({ video: true })
.then(stream => {
    video.srcObject = stream;

    video.onloadedmetadata = () => {
        video.play();

        setInterval(() => {
            if (video.videoWidth === 0) return;
            if (ws.readyState !== WebSocket.OPEN) return;

            canvas.width = video.videoWidth;
            canvas.height = video.videoHeight;

            const ctx = canvas.getContext("2d");
            ctx.drawImage(video, 0, 0);

            const data = canvas.toDataURL("image/jpeg", 0.75).split(",")[1];
            ws.send(data);
        }, 300);
    };
})
.catch(err => {
    statusText.innerText = "Camera Error: " + err.message;
});
