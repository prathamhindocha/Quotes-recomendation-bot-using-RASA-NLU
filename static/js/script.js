// ============================================================
// Chat UI Logic – Quotes Recommendation Chatbot
// ============================================================
// Handles user input, sends messages to the Flask backend
// via fetch(), renders responses, and manages the typing
// indicator with smooth auto-scroll.

(function () {
    "use strict";

    // ---- DOM References ----
    const chatMessages = document.getElementById("chatMessages");
    const userInput    = document.getElementById("userInput");
    const sendBtn      = document.getElementById("sendBtn");
    const welcomeTime  = document.getElementById("welcomeTime");

    // Set the welcome message timestamp
    welcomeTime.textContent = getCurrentTime();

    // ---- Event Listeners ----

    // Send on button click
    sendBtn.addEventListener("click", handleSend);

    // Send on Enter key press
    userInput.addEventListener("keydown", function (e) {
        if (e.key === "Enter" && !e.shiftKey) {
            e.preventDefault();
            handleSend();
        }
    });

    // ---- Core Functions ----

    /**
     * Handle the send action: read input, render user message,
     * call the backend, and render the bot response.
     */
    async function handleSend() {
        const message = userInput.value.trim();
        if (!message) return;

        // Render user message and clear input
        appendMessage(message, "user");
        userInput.value = "";
        userInput.focus();

        // Show typing indicator
        const typingEl = showTypingIndicator();

        try {
            // Send to Flask backend
            const response = await fetch("/chat", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({ message: message }),
            });

            const data = await response.json();
            const botReply = data.response || "Sorry, I didn't understand that.";

            // Remove typing indicator and show bot reply
            removeTypingIndicator(typingEl);
            appendMessage(botReply, "bot");

        } catch (error) {
            removeTypingIndicator(typingEl);
            appendMessage(
                "⚠️ Unable to connect to the server. Please make sure the backend is running.",
                "bot"
            );
        }
    }

    /**
     * Append a message bubble to the chat window.
     * @param {string} text    – The message content
     * @param {string} sender  – "user" or "bot"
     */
    function appendMessage(text, sender) {
        const messageDiv = document.createElement("div");
        messageDiv.classList.add("message", sender === "user" ? "user-message" : "bot-message");

        // Avatar
        const avatarDiv = document.createElement("div");
        avatarDiv.classList.add("message-avatar");
        avatarDiv.textContent = sender === "user" ? "🧑" : "🤖";

        // Bubble
        const bubbleDiv = document.createElement("div");
        bubbleDiv.classList.add("message-bubble");

        // Split text on double newlines into paragraphs for readability
        const paragraphs = text.split("\n\n");
        paragraphs.forEach(function (para) {
            const p = document.createElement("p");
            // Preserve single line breaks within a paragraph
            p.innerHTML = para.replace(/\n/g, "<br>");
            bubbleDiv.appendChild(p);
        });

        // Timestamp
        const timeSpan = document.createElement("span");
        timeSpan.classList.add("message-time");
        timeSpan.textContent = getCurrentTime();
        bubbleDiv.appendChild(timeSpan);

        // Assemble
        messageDiv.appendChild(avatarDiv);
        messageDiv.appendChild(bubbleDiv);
        chatMessages.appendChild(messageDiv);

        // Auto-scroll to bottom
        scrollToBottom();
    }

    /**
     * Show a typing indicator (bouncing dots) in the chat window.
     * @returns {HTMLElement} The typing indicator element for later removal.
     */
    function showTypingIndicator() {
        const messageDiv = document.createElement("div");
        messageDiv.classList.add("message", "bot-message");

        const avatarDiv = document.createElement("div");
        avatarDiv.classList.add("message-avatar");
        avatarDiv.textContent = "🤖";

        const bubbleDiv = document.createElement("div");
        bubbleDiv.classList.add("message-bubble");

        const typingDiv = document.createElement("div");
        typingDiv.classList.add("typing-indicator");
        typingDiv.innerHTML = '<span class="dot"></span><span class="dot"></span><span class="dot"></span>';

        bubbleDiv.appendChild(typingDiv);
        messageDiv.appendChild(avatarDiv);
        messageDiv.appendChild(bubbleDiv);
        chatMessages.appendChild(messageDiv);

        scrollToBottom();
        return messageDiv;
    }

    /**
     * Remove the typing indicator element from the DOM.
     * @param {HTMLElement} el – The typing indicator element
     */
    function removeTypingIndicator(el) {
        if (el && el.parentNode) {
            el.parentNode.removeChild(el);
        }
    }

    /**
     * Smoothly scroll the chat window to the bottom.
     */
    function scrollToBottom() {
        requestAnimationFrame(function () {
            chatMessages.scrollTop = chatMessages.scrollHeight;
        });
    }

    /**
     * Get the current time as a formatted string (HH:MM AM/PM).
     * @returns {string}
     */
    function getCurrentTime() {
        const now = new Date();
        let hours = now.getHours();
        const minutes = String(now.getMinutes()).padStart(2, "0");
        const ampm = hours >= 12 ? "PM" : "AM";
        hours = hours % 12 || 12;
        return hours + ":" + minutes + " " + ampm;
    }

})();
