document.addEventListener("DOMContentLoaded", () => {
    const chatForm = document.getElementById("chat-form");
    const queryInput = document.getElementById("query-input");
    const chatHistory = document.getElementById("chat-history");
    const sendButton = document.getElementById("send-button");

    function scrollToBottom() {
        chatHistory.scrollTop = chatHistory.scrollHeight;
    }

    function addMessage(content, sender, metadata = null) {
        const messageDiv = document.createElement("div");
        messageDiv.className = `message ${sender}-message`;

        const avatar = document.createElement("div");
        avatar.className = "message-avatar";
        avatar.textContent = sender === "user" ? "YOU" : "AI";

        const contentDiv = document.createElement("div");
        contentDiv.className = "message-content";
        
        // Simple markdown parsing for paragraphs
        const formattedContent = content.split('\n\n').map(p => `<p>${p.replace(/\n/g, '<br>')}</p>`).join('');
        contentDiv.innerHTML = formattedContent;

        if (metadata && sender === "agent") {
            const metaDiv = document.createElement("div");
            metaDiv.className = "finops-data";
            metaDiv.innerHTML = `
                <span class="finops-badge">SQL: ${metadata.used_sql ? 'Yes' : 'No'}</span>
                <span class="finops-badge">Vector: ${metadata.used_vector_search ? 'Yes' : 'No'}</span>
                <span class="finops-badge">Time: ${metadata.execution_time_s}s</span>
                <span class="finops-badge">Tokens: ${metadata.total_tokens}</span>
            `;
            contentDiv.appendChild(metaDiv);
        }

        messageDiv.appendChild(avatar);
        messageDiv.appendChild(contentDiv);
        chatHistory.appendChild(messageDiv);
        scrollToBottom();
    }

    function addLoadingIndicator() {
        const messageDiv = document.createElement("div");
        messageDiv.className = "message agent-message loading-message";
        messageDiv.id = "loading-indicator";

        const avatar = document.createElement("div");
        avatar.className = "message-avatar";
        avatar.textContent = "AI";

        const contentDiv = document.createElement("div");
        contentDiv.className = "message-content";
        contentDiv.innerHTML = `
            <div class="typing-indicator">
                <div class="typing-dot"></div>
                <div class="typing-dot"></div>
                <div class="typing-dot"></div>
            </div>
        `;

        messageDiv.appendChild(avatar);
        messageDiv.appendChild(contentDiv);
        chatHistory.appendChild(messageDiv);
        scrollToBottom();
    }

    function removeLoadingIndicator() {
        const loadingDiv = document.getElementById("loading-indicator");
        if (loadingDiv) {
            loadingDiv.remove();
        }
    }

    chatForm.addEventListener("submit", async (e) => {
        e.preventDefault();
        
        const query = queryInput.value.trim();
        if (!query) return;

        // Disable input
        queryInput.value = "";
        queryInput.disabled = true;
        sendButton.disabled = true;

        // Add user message
        addMessage(query, "user");
        
        // Add loading state
        addLoadingIndicator();
        
        const loadingDiv = document.getElementById("loading-indicator");
        const statusText = document.createElement("div");
        statusText.className = "status-text";
        statusText.style.fontSize = "0.85rem";
        statusText.style.color = "var(--primary)";
        statusText.style.marginBottom = "10px";
        statusText.style.fontWeight = "500";
        statusText.textContent = "Connecting to agent...";
        
        const typingIndicator = loadingDiv.querySelector(".typing-indicator");
        typingIndicator.parentNode.insertBefore(statusText, typingIndicator);

        try {
            const response = await fetch("/query/stream", {
                method: "POST",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify({ query: query })
            });

            if (!response.ok) {
                throw new Error(`Server error: ${response.status}`);
            }

            const reader = response.body.getReader();
            const decoder = new TextDecoder("utf-8");
            let buffer = "";

            while (true) {
                const { done, value } = await reader.read();
                if (done) break;
                
                buffer += decoder.decode(value, { stream: true });
                const lines = buffer.split('\n');
                buffer = lines.pop(); // Keep the last incomplete line in buffer

                for (const line of lines) {
                    if (line.trim() === "") continue;
                    try {
                        const data = JSON.parse(line);
                        if (data.type === "status") {
                            statusText.textContent = data.message;
                        } else if (data.type === "result") {
                            removeLoadingIndicator();
                            addMessage(data.answer, "agent", {
                                used_sql: data.used_sql,
                                used_vector_search: data.used_vector_search,
                                execution_time_s: data.execution_time_s,
                                total_tokens: data.total_tokens
                            });
                        } else if (data.type === "error") {
                            throw new Error(data.message);
                        }
                    } catch (err) {
                        console.error("Error parsing JSON:", err);
                    }
                }
            }

        } catch (error) {
            console.error("Error:", error);
            removeLoadingIndicator();
            addMessage("I'm sorry, I encountered an error connecting to the servers: " + error.message, "agent");
        } finally {
            // Re-enable input
            queryInput.disabled = false;
            sendButton.disabled = false;
            queryInput.focus();
        }
    });
});
