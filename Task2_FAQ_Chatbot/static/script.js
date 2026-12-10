// College FAQ Chatbot - Frontend Logic
// Manages message rendering, welcome message, form submission, Enter key support,
// auto-scrolling, and communication with the Flask /chat endpoint.

const chatForm = document.getElementById("chatForm");
const userInput = document.getElementById("userInput");
const sendBtn = document.getElementById("sendBtn");
const clearChatBtn = document.getElementById("clearChatBtn");
const chatMessages = document.getElementById("chatMessages");
const inputWarning = document.getElementById("inputWarning");
const suggestionChips = document.querySelectorAll(".suggestion-chip");

const WELCOME_MESSAGE =
    "Hello! Welcome to the College FAQ Chatbot. Ask me anything about admissions, courses, departments, hostel, transport, library timings, fees, scholarships, or placements.";

// Scroll chat window smoothly to the newest message
function scrollToBottom() {
    chatMessages.scrollTop = chatMessages.scrollHeight;
}

// Show or clear the empty-input warning
function showWarning(message) {
    inputWarning.textContent = message;
    inputWarning.classList.remove("hidden");
}

function hideWarning() {
    inputWarning.textContent = "";
    inputWarning.classList.add("hidden");
}

// Create and append a chat bubble ("user" or "bot")
function appendMessage(sender, text, isTyping = false) {
    const row = document.createElement("div");
    row.classList.add("message-row", sender);

    const senderLabel = document.createElement("span");
    senderLabel.classList.add("message-sender");
    senderLabel.textContent = sender === "user" ? "You" : "FAQ Bot";

    const bubble = document.createElement("div");
    bubble.classList.add("message-bubble");
    if (isTyping) {
        bubble.classList.add("typing");
    }
    bubble.textContent = text;

    row.appendChild(senderLabel);
    row.appendChild(bubble);
    chatMessages.appendChild(row);
    scrollToBottom();

    return row;
}

// Initialize chat with the welcome message
function showWelcomeMessage() {
    chatMessages.innerHTML = "";
    appendMessage("bot", WELCOME_MESSAGE);
}

// Send a question to the Flask backend and display the reply
async function sendMessage(questionText) {
    const trimmedText = questionText.trim();

    if (!trimmedText) {
        showWarning("Please type a question before clicking Send.");
        userInput.focus();
        return;
    }

    hideWarning();
    appendMessage("user", trimmedText);
    userInput.value = "";

    // Disable controls briefly while waiting for the backend response
    sendBtn.disabled = true;
    const typingIndicator = appendMessage("bot", "Thinking...", true);

    try {
        const response = await fetch("/chat", {
            method: "POST",
            headers: {
                "Content-Type": "application/json",
            },
            body: JSON.stringify({ message: trimmedText }),
        });

        const data = await response.json();
        typingIndicator.remove();

        if (!response.ok) {
            appendMessage("bot", data.error || "Sorry, something went wrong. Please try again.");
            return;
        }

        appendMessage("bot", data.answer);
    } catch (error) {
        typingIndicator.remove();
        appendMessage(
            "bot",
            "Unable to reach the server. Please make sure the Flask app is running."
        );
    } finally {
        sendBtn.disabled = false;
        userInput.focus();
    }
}

// Handle form submission (supports both Send button click and Enter key)
chatForm.addEventListener("submit", function (event) {
    event.preventDefault();
    sendMessage(userInput.value);
});

// Hide validation warning as soon as the user starts typing
userInput.addEventListener("input", function () {
    if (userInput.value.trim()) {
        hideWarning();
    }
});

// Reset the conversation back to the welcome message
clearChatBtn.addEventListener("click", function () {
    hideWarning();
    showWelcomeMessage();
    userInput.focus();
});

// Allow clicking suggested question chips to ask immediately
suggestionChips.forEach(function (chip) {
    chip.addEventListener("click", function () {
        const question = chip.getAttribute("data-question") || "";
        sendMessage(question);
    });
});

// Display welcome message when the page opens
showWelcomeMessage();
userInput.focus();
