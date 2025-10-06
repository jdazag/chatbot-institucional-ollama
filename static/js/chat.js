async function sendText() {
  const promptInput = document.getElementById('prompt');
  const chat = document.getElementById('chat');
  const status = document.getElementById('status');
  const prompt = promptInput.value.trim();
  if (!prompt) return;

  chat.innerHTML += `<div class="msg user"><b>Tú:</b> ${prompt}</div>`;
  promptInput.value = '';
  status.textContent = "Pensando...";

  const response = await fetch('/ask_text', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ prompt })
  });

  const reader = response.body.getReader();
  const decoder = new TextDecoder();
  let botMsg = document.createElement('div');
  botMsg.classList.add('msg', 'bot');
  chat.appendChild(botMsg);

  while (true) {
    const { done, value } = await reader.read();
    if (done) break;
    const chunk = decoder.decode(value);
    botMsg.textContent += chunk;
    chat.scrollTop = chat.scrollHeight;
  }

  status.textContent = "";
}

async function clearChat() {
  await fetch('/clear');
  document.getElementById('chat').innerHTML = '';
}
