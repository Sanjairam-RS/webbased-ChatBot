// Connect to FastAPI WebSocket
const socket = new WebSocket("ws://localhost:8000/lamachat");

// When connection opens
socket.onopen = () => {
  console.log("✅ Connected to WebSocket");
};

// When message received
socket.onmessage = (event) => {
  const chat = document.getElementById("chat");
  chat.textContent += "\n" + event.data;
};

// Send message function (called from HTML)
function sendMessage() {
  const input = document.getElementById("msg");
  const message = input.value;

  if (!message) return;

  socket.send(message);
  input.value = "";
}