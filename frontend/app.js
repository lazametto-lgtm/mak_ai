// app.js — lógica del frontend de mako_ai

let recognition = null;
let grabando = false;

// Reconocimiento de voz del navegador (opcional)
if (window.SpeechRecognition || window.webkitSpeechRecognition) {
    const SR = window.SpeechRecognition || window.webkitSpeechRecognition;
    recognition = new SR();
    recognition.lang = 'es-ES';
    recognition.onresult = (e) => {
        document.getElementById('user-input').value = e.results[0][0].transcript;
        sendMessage();
    };
    recognition.onend = () => setGrabando(false);
    recognition.onerror = () => setGrabando(false);
}

function toggleVoice() {
    if (!recognition) { alert('Tu navegador no soporta reconocimiento de voz'); return; }
    grabando ? recognition.stop() : recognition.start();
    setGrabando(!grabando);
}

function setGrabando(v) {
    grabando = v;
    document.getElementById('btn-voice').classList.toggle('recording', v);
}

function escapeHtml(s) {
    return s.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;')
            .replace(/"/g, '&quot;').replace(/'/g, '&#039;');
}

function formatResponse(text) {
    return escapeHtml(text)
        .replace(/```python\n([\s\S]*?)```/g, '<pre><code>$1</code></pre>')
        .replace(/```([\s\S]*?)```/g, '<pre><code>$1</code></pre>')
        .replace(/`([^`]+)`/g, '<code style="background:#333;padding:2px 6px;border-radius:4px;">$1</code>')
        .replace(/\n/g, '<br>');
}

function addMessage(html, tipo, codigo = null) {
    const container = document.getElementById('chat');
    const div = document.createElement('div');
    div.className = `msg ${tipo}-msg`;
    div.innerHTML = html;

    if (codigo) {
        const enc = btoa(unescape(encodeURIComponent(codigo)));
        const actions = document.createElement('div');
        actions.className = 'code-actions';
        actions.innerHTML = `
            <button class="btn-small btn-copy" onclick="copyCode('${enc}')">Copiar</button>
            <button class="btn-small btn-save" onclick="saveCode('${enc}')">Guardar .py</button>
            <button class="btn-small btn-run" onclick="runCode('${enc}')">Ejecutar</button>`;
        div.appendChild(actions);
    }

    container.appendChild(div);
    container.scrollTop = container.scrollHeight;
}

async function sendMessage() {
    const input = document.getElementById('user-input');
    const message = input.value.trim();
    if (!message) return;

    addMessage(escapeHtml(message), 'user');
    input.value = '';
    document.getElementById('typing').classList.add('active');

    try {
        const r = await fetch('/chat', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ message })
        });
        const data = await r.json();
        document.getElementById('typing').classList.remove('active');
        addMessage(formatResponse(data.response), 'ai', data.codigo);
        speak(data.response);
    } catch (e) {
        document.getElementById('typing').classList.remove('active');
        addMessage('Error de conexión con Ollama local', 'ai');
    }
}

function speak(text) {
    if (!('speechSynthesis' in window)) return;
    const clean = text.replace(/```[\s\S]*?```/g, 'bloque de código').replace(/[#*_]/g, '');
    const u = new SpeechSynthesisUtterance(clean);
    u.lang = 'es-ES';
    speechSynthesis.speak(u);
}

// Utilidades para los bloques de código
const dec = (enc) => decodeURIComponent(escape(atob(enc)));

function copyCode(enc) { navigator.clipboard.writeText(dec(enc)); showToast('Código copiado'); }

function saveCode(enc) {
    const blob = new Blob([dec(enc)], { type: 'text/x-python' });
    const a = document.createElement('a');
    a.href = URL.createObjectURL(blob);
    a.download = 'mako_ai_' + Date.now() + '.py';
    a.click();
    showToast('Archivo descargado');
}

async function runCode(enc) {
    const r = await fetch('/execute', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ code: dec(enc) })
    });
    const data = await r.json();
    alert('Resultado:\n\n' + (data.output || data.error || 'Sin salida'));
}

function showToast(msg) {
    const t = document.createElement('div');
    t.style.cssText = 'position:fixed;bottom:20px;right:20px;background:#00d4ff;color:#0f0c29;padding:12px 24px;border-radius:8px;z-index:1000;';
    t.textContent = msg;
    document.body.appendChild(t);
    setTimeout(() => t.remove(), 2500);
}

document.getElementById('user-input').addEventListener('keydown', (e) => {
    if (e.key === 'Enter' && !e.shiftKey) { e.preventDefault(); sendMessage(); }
});
