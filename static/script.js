const socket = io();

const messageForm = document.getElementById("message-form");
const messageInput = document.getElementById("message-input");
const messagesContainer = document.getElementById("messages-container");
const connectionStatus = document.getElementById("connection-status");

// scroll to the latest message
function scrollToBottom() {
    messagesContainer.scrollTop = messagesContainer.scrollHeight;
}

scrollToBottom();

// connection status
socket.on("connect", () => {
    connectionStatus.textContent = "Connected";
    connectionStatus.className = "connection-status connected";
});

socket.on("disconnect", () => {
    connectionStatus.textContent = "Disconnected. Reconnecting...";
    connectionStatus.className = "connection-status disconnected";
});

// send a message
messageForm.addEventListener("submit", (event) => {
    event.preventDefault();

    const message = messageInput.value.trim();

    if (!message) {
        return;
    }

    socket.emit("send_message", {
        message: message
    });

    messageInput.value = "";
    messageInput.focus();
});

// receive new messages
socket.on("new_message", (data) => {
    const messageElement = document.createElement("div");
    messageElement.className = "message";

    const infoElement = document.createElement("div");
    infoElement.className = "message-info";

    const usernameElement = document.createElement("strong");
    usernameElement.textContent = data.username;

    const timeElement = document.createElement("span");
    timeElement.textContent = new Date().toLocaleString([], {
    month: "short",
    day: "numeric",
    hour: "numeric",
    minute: "2-digit"
});

    const textElement = document.createElement("p");
    textElement.textContent = data.message;

    infoElement.appendChild(usernameElement);
    infoElement.appendChild(timeElement);

    messageElement.appendChild(infoElement);
    messageElement.appendChild(textElement);

    messagesContainer.appendChild(messageElement);

    scrollToBottom();
});