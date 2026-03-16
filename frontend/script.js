const chatWindow = document.getElementById('chat-window');
const chatForm = document.getElementById('chat-form');
const chatInput = document.getElementById('chat-input');
const sendBtn = document.getElementById('send-btn');
const typingIndicator = document.getElementById('typing-indicator');
const resumeUpload = document.getElementById('resume-upload');
const uploadStatus = document.getElementById('upload-status');
const jdInput = document.getElementById('jd-input');
const matchBtn = document.getElementById('match-btn');
const jdStatus = document.getElementById('jd-status');

let sessionId = null;

// Basic markdown parser for bold, italic, and lists
function parseMarkdown(text) {
    let parsed = text
        .replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>')
        .replace(/\*(.*?)\*/g, '<em>$1</em>')
        .replace(/\n\n/g, '<br><br>')
        .replace(/\n/g, '<br>');
        
    // Handle bullet points
    parsed = parsed.replace(/(<br>)*- (.*?)(?=(<br>|$))/g, '<li>$2</li>');
    if (parsed.includes('<li>')) {
        parsed = parsed.replace(/<li>.*<\/li>/s, match => `<ul>${match}</ul>`);
    }
    
    return parsed;
}

function addMessage(content, isUser = false) {
    const msgDiv = document.createElement('div');
    msgDiv.className = `message ${isUser ? 'user-msg' : 'system-msg'}`;
    
    const formattedContent = isUser ? content : parseMarkdown(content);
    
    msgDiv.innerHTML = `
        <div class="msg-bubble">
            ${formattedContent}
        </div>
    `;
    
    chatWindow.appendChild(msgDiv);
    chatWindow.scrollTop = chatWindow.scrollHeight;
}

function showTyping() {
    typingIndicator.style.display = 'flex';
    chatWindow.scrollTop = chatWindow.scrollHeight;
    sendBtn.disabled = true;
}

function hideTyping() {
    typingIndicator.style.display = 'none';
    sendBtn.disabled = false;
}

chatForm.addEventListener('submit', async (e) => {
    e.preventDefault();
    const message = chatInput.value.trim();
    if (!message) return;

    addMessage(message, true);
    chatInput.value = '';
    showTyping();

    try {
        const response = await fetch('/api/chat', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ message: message, session_id: sessionId })
        });

        const data = await response.json();
        sessionId = data.session_id;
        hideTyping();
        addMessage(data.response, false);
    } catch (error) {
        hideTyping();
        console.error('Chat error:', error);
        addMessage('Sorry, I encountered an error connecting to the server.', false);
    }
});

resumeUpload.addEventListener('change', async (e) => {
    const file = e.target.files[0];
    if (!file) return;

    uploadStatus.textContent = `Uploading ${file.name}...`;
    uploadStatus.style.color = '#3b82f6';
    
    const formData = new FormData();
    formData.append('file', file);
    if (sessionId) {
        formData.append('session_id', sessionId);
    }

    try {
        const response = await fetch('/api/upload', {
            method: 'POST',
            body: formData
        });

        const data = await response.json();
        
        if (response.ok) {
            sessionId = data.session_id;
            uploadStatus.textContent = 'Upload complete.';
            uploadStatus.style.color = '#10b981';
            addMessage(`I've reviewed your resume (${file.name}). Here is a quick summary:\n\n${data.summary}`, false);
        } else {
            uploadStatus.textContent = `Error: ${data.detail || 'Upload failed'}`;
            uploadStatus.style.color = '#ef4444';
        }
    } catch (error) {
        console.error('Upload error:', error);
        uploadStatus.textContent = 'Upload failed.';
        uploadStatus.style.color = '#ef4444';
    }
});

matchBtn.addEventListener('click', async () => {
    const jdText = jdInput.value.trim();
    if (!jdText) {
        jdStatus.textContent = 'Please paste a JD first!';
        jdStatus.style.color = '#ef4444';
        return;
    }

    if (!sessionId) {
        jdStatus.textContent = 'Please upload your resume first!';
        jdStatus.style.color = '#ef4444';
        return;
    }

    jdStatus.textContent = 'Analyzing match...';
    jdStatus.style.color = '#3b82f6';

    try {
        const response = await fetch('/api/job-description', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ jd_text: jdText, session_id: sessionId })
        });

        if (response.ok) {
            jdStatus.textContent = 'JD Saved. Matching...';
            jdStatus.style.color = '#10b981';
            
            addMessage("Please match my resume against the Job Description I provided and give me a score.", true);
            showTyping();
            
            const chatResp = await fetch('/api/chat', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ message: "Please match my resume against the Job Description I provided and give me a score.", session_id: sessionId })
            });
            const chatData = await chatResp.json();
            hideTyping();
            addMessage(chatData.response, false);
            jdInput.value = '';
        } else {
            jdStatus.textContent = 'Failed to save JD.';
            jdStatus.style.color = '#ef4444';
        }
    } catch (error) {
        console.error('JD Error:', error);
        jdStatus.textContent = 'Network error.';
        jdStatus.style.color = '#ef4444';
    }
});
