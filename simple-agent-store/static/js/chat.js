/* global marked */
'use strict';

let currentSessionId = null;

// ── Send message ────────────────────────────────────────────────────────
async function sendMessage(event) {
    event.preventDefault();

    const input   = document.getElementById('message-input');
    const sendBtn = document.getElementById('send-btn');
    const message = input.value.trim();
    if (!message || sendBtn.disabled) return;

    // Assign session if none exists yet
    if (!currentSessionId) {
        currentSessionId = generateUUID();
    }

    // Remove welcome state on first message
    document.getElementById('welcome-state')?.remove();

    // Append user message and clear input
    appendMessage('user', message);
    input.value = '';

    // Disable controls while waiting
    input.disabled  = true;
    sendBtn.disabled = true;

    const typingEl = showTyping();

    try {
        const res = await fetch('/api/send', {
            method:  'POST',
            headers: { 'Content-Type': 'application/json' },
            body:    JSON.stringify({ message, session_id: currentSessionId }),
        });

        if (!res.ok) throw new Error(`HTTP ${res.status}`);
        const data = await res.json();

        typingEl.remove();
        appendMessage('assistant', data.response);
        updateSessions(data.sessions);
    } catch (err) {
        typingEl.remove();
        appendError('Error al conectar con el servidor. Inténtalo de nuevo.');
    } finally {
        input.disabled   = false;
        sendBtn.disabled = false;
        input.focus();
    }
}

// ── Load session history ────────────────────────────────────────────────
async function switchSession(sessionId, title) {
    currentSessionId = sessionId;
    document.getElementById('chat-title').textContent = '💬 ' + title;

    // Mark active in sidebar
    document.querySelectorAll('.session-item').forEach(el => {
        el.classList.toggle('active', el.dataset.id === sessionId);
    });

    const container = document.getElementById('messages-container');
    container.innerHTML = '<div class="loading-history">Cargando historial…</div>';

    try {
        const res  = await fetch(`/api/history/${encodeURIComponent(sessionId)}`);
        const data = await res.json();
        container.innerHTML = '';
        if (data.history.length === 0) {
            container.innerHTML = '<div class="welcome-state" id="welcome-state">' +
                '<div class="welcome-icon">💬</div><p>Conversación vacía</p></div>';
        } else {
            data.history.forEach(msg => appendMessage(msg.role, msg.content));
        }
    } catch {
        container.innerHTML = '';
        appendError('No se pudo cargar el historial.');
    }
}

// ── Create new session ──────────────────────────────────────────────────
async function newSession() {
    try {
        const res  = await fetch('/api/sessions', { method: 'POST' });
        const data = await res.json();
        currentSessionId = data.session_id;
    } catch {
        currentSessionId = generateUUID();
    }

    const container = document.getElementById('messages-container');
    container.innerHTML =
        '<div class="welcome-state" id="welcome-state">' +
        '<div class="welcome-icon">🤖</div>' +
        '<h2>Nueva conversación</h2>' +
        '<p>¿En qué puedo ayudarte?</p></div>';

    document.getElementById('chat-title').textContent = '🤖 BizAgent';
    document.querySelectorAll('.session-item').forEach(el => el.classList.remove('active'));
    document.getElementById('message-input').focus();
}

// ── Append messages ─────────────────────────────────────────────────────
function appendMessage(role, content) {
    const container = document.getElementById('messages-container');

    const wrapper = document.createElement('div');
    wrapper.className = `message message-${role}`;

    const bubble = document.createElement('div');
    bubble.className = 'message-bubble';

    if (role === 'assistant') {
        const avatar = document.createElement('span');
        avatar.className = 'msg-avatar';
        avatar.textContent = '🤖';
        bubble.appendChild(avatar);
    }

    const contentEl = document.createElement('div');
    contentEl.className = 'message-content';

    if (role === 'assistant' && window.marked) {
        contentEl.innerHTML = marked.parse(content);
    } else {
        contentEl.textContent = content;
    }

    bubble.appendChild(contentEl);

    if (role === 'user') {
        const avatar = document.createElement('span');
        avatar.className = 'msg-avatar';
        avatar.textContent = '👤';
        bubble.appendChild(avatar);
    }

    wrapper.appendChild(bubble);
    container.appendChild(wrapper);
    scrollToBottom();
}

function appendError(msg) {
    const container = document.getElementById('messages-container');
    const el = document.createElement('div');
    el.style.cssText = 'text-align:center;color:#dc2626;font-size:.85rem;padding:8px 0;';
    el.textContent = '⚠ ' + msg;
    container.appendChild(el);
    scrollToBottom();
}

// ── Typing indicator ────────────────────────────────────────────────────
function showTyping() {
    const container = document.getElementById('messages-container');
    const wrapper   = document.createElement('div');
    wrapper.className = 'message message-assistant';

    wrapper.innerHTML =
        '<div class="message-bubble">' +
        '<span class="msg-avatar">🤖</span>' +
        '<div class="typing-indicator">' +
        '<div class="typing-dot"></div>' +
        '<div class="typing-dot"></div>' +
        '<div class="typing-dot"></div>' +
        '</div></div>';

    container.appendChild(wrapper);
    scrollToBottom();
    return wrapper;
}

// ── Update session sidebar ──────────────────────────────────────────────
function updateSessions(sessions) {
    const list = document.getElementById('sessions-list');
    if (!sessions || sessions.length === 0) return;

    list.innerHTML = sessions.map(s => {
        const active  = s.id === currentSessionId ? ' active' : '';
        const title   = escapeHtml(s.title);
        const titleJs = s.title.replace(/\\/g, '\\\\').replace(/'/g, "\\'");
        return `<div class="session-item${active}" data-id="${escapeAttr(s.id)}"
                     onclick="switchSession('${escapeAttr(s.id)}', '${titleJs}')">
                    <svg class="session-icon" width="14" height="14" viewBox="0 0 24 24"
                         fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round">
                        <path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"/>
                    </svg>
                    <span class="session-title">${title}</span>
                </div>`;
    }).join('');
}

// ── Helpers ─────────────────────────────────────────────────────────────
function scrollToBottom() {
    const c = document.getElementById('messages-container');
    c.scrollTop = c.scrollHeight;
}

function generateUUID() {
    return 'xxxxxxxx-xxxx-4xxx-yxxx-xxxxxxxxxxxx'.replace(/[xy]/g, c => {
        const r = Math.random() * 16 | 0;
        return (c === 'x' ? r : (r & 0x3 | 0x8)).toString(16);
    });
}

function escapeHtml(str) {
    return String(str)
        .replace(/&/g, '&amp;')
        .replace(/</g, '&lt;')
        .replace(/>/g, '&gt;')
        .replace(/"/g, '&quot;');
}

function escapeAttr(str) {
    return String(str).replace(/"/g, '&quot;').replace(/'/g, '&#39;');
}
