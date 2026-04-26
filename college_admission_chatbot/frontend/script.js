const API_BASE = "http://localhost:8000/api";
let currentMode = 'chat'; // 'chat' or 'checklist'
let sessionId = generateSessionId();

// Checklist State locally to send in API
let checklistState = {};

document.addEventListener("DOMContentLoaded", () => {
    document.getElementById("session-id-display").innerText = sessionId.substring(0, 8);
});

function generateSessionId() {
    return Math.random().toString(36).substring(2, 15);
}

function resetSession() {
    sessionId = generateSessionId();
    document.getElementById("session-id-display").innerText = sessionId.substring(0, 8);
    checklistState = {};
    document.getElementById("chat-messages").innerHTML = `
        <div class="message ai-message">
            Session reset. Hello! I'm your College Admission Assistant. How can I help you today?
        </div>
    `;
    if(currentMode === 'checklist') {
        initChecklist();
    }
}

function switchMode(mode) {
    if (currentMode === mode) return;
    
    currentMode = mode;
    
    // Update UI
    document.getElementById("btn-chat").classList.toggle("active", mode === 'chat');
    document.getElementById("btn-checklist").classList.toggle("active", mode === 'checklist');
    
    document.getElementById("mode-title").innerText = mode === 'chat' ? "Ask Anything" : "Guided Checklist";
    document.getElementById("mode-subtitle").innerText = mode === 'chat' 
        ? "Ask me anything about college admissions." 
        : "Let's find the perfect college for you step-by-step.";
        
    document.getElementById("chat-messages").innerHTML = "";
    
    if (mode === 'checklist') {
        initChecklist();
    } else {
        appendMessage("Hello! I'm your College Admission Assistant. Ask me any question!", "ai-message");
    }
}

function appendMessage(text, className) {
    const messagesDiv = document.getElementById("chat-messages");
    const msgDiv = document.createElement("div");
    msgDiv.className = `message ${className}`;
    msgDiv.innerHTML = text; // allow basic HTML for formatting
    messagesDiv.appendChild(msgDiv);
    messagesDiv.scrollTop = messagesDiv.scrollHeight;
}

function appendCollegeCards(results) {
    if(!results || results.length === 0) return;
    let html = '<div class="results-container">';
    results.forEach(res => {
        html += `
            <div class="college-card">
                <h4>${res.college_name || 'Unknown'}</h4>
                <p>Location: ${res.state || 'Unknown'}</p>
                <p>Branch: ${res.department || 'Unknown'}</p>
                <p>Cutoff: ${res.minimum_percentage || 'Unknown'}</p>
            </div>
        `;
    });
    html += '</div>';
    appendMessage(html, "ai-message");
}

function appendSources(sources) {
    if(!sources || sources.length === 0) return;
    let html = '<br><br><strong>Sources:</strong><br>';
    sources.forEach(src => {
        html += `<span class="source-badge">${src}</span>`;
    });
    appendMessage(html, "ai-message");
}

function showLoading(show) {
    document.getElementById("loading").classList.toggle("hidden", !show);
}

function handleKeyPress(e) {
    if (e.key === "Enter") {
        sendMessage();
    }
}

async function sendMessage() {
    const inputEl = document.getElementById("user-input");
    const text = inputEl.value.trim();
    if (!text) return;

    appendMessage(text, "user-message");
    inputEl.value = "";
    showLoading(true);

    if (currentMode === 'chat') {
        await sendChatRequest(text);
    } else {
        await sendChecklistRequest(text);
    }
}

async function sendChatRequest(query) {
    try {
        const response = await fetch(`${API_BASE}/chat`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ session_id: sessionId, query: query })
        });
        const data = await response.json();
        showLoading(false);
        if (response.ok && data.reply) {
            appendMessage(data.reply, "ai-message");
            if(data.source_colleges) appendSources(data.source_colleges);
        } else if (data.detail) {
            appendMessage(`Backend Error: ${data.detail}`, "ai-message");
        } else {
            appendMessage("Sorry, an error occurred.", "ai-message");
        }
    } catch (err) {
        showLoading(false);
        appendMessage("Error connecting to server.", "ai-message");
    }
}

// Simple state machine for frontend checklist to know which field to map the answer to
// The backend just asks for missing fields in a predefined order.
// This means we need to infer what question the user is answering based on what's missing.
async function initChecklist() {
    checklistState = {};
    await triggerChecklistBackend();
}

async function triggerChecklistBackend() {
    showLoading(true);
    try {
        const response = await fetch(`${API_BASE}/checklist`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ session_id: sessionId, ...checklistState })
        });
        const data = await response.json();
        showLoading(false);
        appendMessage(data.reply, "ai-message");
        
        if (data.is_complete && data.results && data.results.length > 0) {
            // Backend formats it completely in the reply string now.
            // Switch to Chat mode silently so the user can ask follow-up questions about these colleges!
            currentMode = 'chat';
            document.getElementById("btn-chat").classList.add("active");
            document.getElementById("btn-checklist").classList.remove("active");
            document.getElementById("mode-title").innerText = "Ask Anything";
            document.getElementById("mode-subtitle").innerText = "Ask follow-up questions about your matches!";
        }
    } catch (err) {
        showLoading(false);
        appendMessage("Error connecting to server.", "ai-message");
    }
}

async function sendChecklistRequest(answer) {
    // Determine which field is missing and assign the answer to it
    // Based on backend logic: name, preferred_state, stream, entrance_exam, preferred_branch, marks_percentage, category
    if (!checklistState.name) checklistState.name = answer;
    else if (!checklistState.preferred_state) checklistState.preferred_state = answer;
    else if (!checklistState.stream) checklistState.stream = answer;
    else if (!checklistState.entrance_exam) checklistState.entrance_exam = answer;
    else if (!checklistState.preferred_branch) checklistState.preferred_branch = answer;
    else if (!checklistState.marks_percentage) checklistState.marks_percentage = answer;
    else if (!checklistState.category) checklistState.category = answer;
    
    await triggerChecklistBackend();
}
