document.addEventListener('DOMContentLoaded', () => {
    const chatHistory = document.getElementById('chat-history');
    const promptInput = document.getElementById('prompt-input');
    const sendBtn = document.getElementById('send-btn');
    
    // Modal elements
    const emailModal = document.getElementById('email-modal');
    const taskSubjectInput = document.getElementById('task-subject');
    const cancelEmailBtn = document.getElementById('cancel-email-btn');
    const confirmEmailBtn = document.getElementById('confirm-email-btn');

    let currentResponseContent = "";

    // Parse markdown config
    marked.setOptions({
        breaks: true,
        gfm: true
    });

    sendBtn.addEventListener('click', handleSend);
    
    // Allow Cmd+Enter or Ctrl+Enter to send
    promptInput.addEventListener('keydown', (e) => {
        if ((e.metaKey || e.ctrlKey) && e.key === 'Enter') {
            handleSend();
        }
    });

    async function handleSend() {
        const prompt = promptInput.value.trim();
        if (!prompt) return;

        // Add user message to UI
        appendMessage('user', prompt);
        promptInput.value = '';

        // Add loading indicator
        const loadingId = 'loading-' + Date.now();
        appendLoading(loadingId);

        try {
            const response = await fetch('/api/chat', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ prompt: prompt })
            });

            const data = await response.json();
            removeLoading(loadingId);

            if (!response.ok) {
                appendMessage('system', `Error: ${data.detail || 'Something went wrong.'}`);
                return;
            }

            currentResponseContent = data.response;
            appendSystemMessageWithAction(currentResponseContent);

        } catch (error) {
            removeLoading(loadingId);
            appendMessage('system', `Network Error: ${error.message}`);
        }
    }

    function appendMessage(sender, text) {
        const msgDiv = document.createElement('div');
        msgDiv.className = `message ${sender}`;
        
        const contentDiv = document.createElement('div');
        contentDiv.className = 'message-content';
        
        if (sender === 'system') {
            contentDiv.innerHTML = marked.parse(text);
        } else {
            contentDiv.textContent = text;
        }

        msgDiv.appendChild(contentDiv);
        chatHistory.appendChild(msgDiv);
        scrollToBottom();
    }

    function appendSystemMessageWithAction(markdownText) {
        const msgDiv = document.createElement('div');
        msgDiv.className = `message system`;
        
        const contentDiv = document.createElement('div');
        contentDiv.className = 'message-content';
        contentDiv.innerHTML = marked.parse(markdownText);
        
        const actionBar = document.createElement('div');
        actionBar.className = 'action-bar';
        
        const emailBtn = document.createElement('button');
        emailBtn.className = 'btn primary small';
        emailBtn.innerHTML = `
            <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M4 4h16c1.1 0 2 .9 2 2v12c0 1.1-.9 2-2 2H4c-1.1 0-2-.9-2-2V6c0-1.1.9-2 2-2z"></path><polyline points="22,6 12,13 2,6"></polyline></svg>
            寄送至 TickTick
        `;
        
        emailBtn.onclick = () => {
            // Pre-fill subject based on first line or generic
            const firstLine = markdownText.split('\\n')[0].replace(/#/g, '').trim();
            taskSubjectInput.value = firstLine.substring(0, 30) || "Gemini 分析報告";
            emailModal.classList.add('active');
        };

        actionBar.appendChild(emailBtn);
        msgDiv.appendChild(contentDiv);
        msgDiv.appendChild(actionBar);
        
        chatHistory.appendChild(msgDiv);
        scrollToBottom();
    }

    function appendLoading(id) {
        const msgDiv = document.createElement('div');
        msgDiv.id = id;
        msgDiv.className = `message system`;
        msgDiv.innerHTML = `
            <div class="message-content">
                <div class="loading">
                    <div class="spinner"></div>
                    <span>正在分析 TickTick 資料...</span>
                </div>
            </div>
        `;
        chatHistory.appendChild(msgDiv);
        scrollToBottom();
    }

    function removeLoading(id) {
        const el = document.getElementById(id);
        if (el) el.remove();
    }

    function scrollToBottom() {
        chatHistory.scrollTop = chatHistory.scrollHeight;
    }

    // Modal Logic
    cancelEmailBtn.addEventListener('click', () => {
        emailModal.classList.remove('active');
    });

    confirmEmailBtn.addEventListener('click', async () => {
        const subject = taskSubjectInput.value.trim();
        if (!subject) return alert("請輸入標題");

        const originalText = confirmEmailBtn.innerText;
        confirmEmailBtn.innerText = "寄送中...";
        confirmEmailBtn.disabled = true;

        try {
            const response = await fetch('/api/send_email', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ 
                    subject: subject,
                    content: currentResponseContent 
                })
            });

            const data = await response.json();
            
            if (response.ok) {
                alert("✅ 成功寄送至 TickTick!");
                emailModal.classList.remove('active');
            } else {
                alert("❌ 寄送失敗: " + (data.detail || '未知錯誤'));
            }
        } catch (error) {
            alert("❌ 網路錯誤: " + error.message);
        } finally {
            confirmEmailBtn.innerText = originalText;
            confirmEmailBtn.disabled = false;
        }
    });
});
