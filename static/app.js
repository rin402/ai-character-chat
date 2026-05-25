// ===== DOM 引用 =====
const input = document.getElementById("userInput");
const sendBtn = document.getElementById("sendBtn");
const resetBtn = document.getElementById("resetBtn");
const dialogueText = document.getElementById("dialogueText");
const emotionBadge = document.getElementById("emotionBadge");
const voicePlayer = document.getElementById("voicePlayer");
const sprites = document.querySelectorAll(".sprite");

// ===== 切换立绘 =====
function switchEmotion(emotion) {
  let matched = false;
  sprites.forEach((img) => {
    if (img.dataset.emotion === emotion) {
      img.classList.add("active");
      matched = true;
    } else {
      img.classList.remove("active");
    }
  });
  // 如果对应情绪图片不存在,降级到 normal
  if (!matched) {
    sprites.forEach((img) => {
      img.classList.toggle("active", img.dataset.emotion === "normal");
    });
  }
  emotionBadge.textContent = emotion;
}

// ===== 打字机效果 =====
let typingTimer = null;
function typeText(text, speed = 60) {
  clearTimeout(typingTimer);
  dialogueText.textContent = "";
  dialogueText.classList.add("typing");
  let i = 0;
  function step() {
    if (i < text.length) {
      dialogueText.textContent += text[i++];
      typingTimer = setTimeout(step, speed);
    } else {
      dialogueText.classList.remove("typing");
    }
  }
  step();
}

// ===== 发送消息 =====
async function sendMessage() {
  const message = input.value.trim();
  if (!message) return;

  sendBtn.disabled = true;
  input.value = "";
  dialogueText.textContent = "……";
  dialogueText.classList.remove("typing");

  try {
    const res = await fetch("/chat", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ message }),
    });

    if (!res.ok) {
      const err = await res.json().catch(() => ({}));
      throw new Error(err.detail || `HTTP ${res.status}`);
    }

    const data = await res.json();

    // 1. 切换立绘
    switchEmotion(data.emotion);

    // 2. 打字机显示文字
    typeText(data.text);

    // 3. 播放语音
    if (data.audio_url) {
      voicePlayer.src = data.audio_url;
      voicePlayer.play().catch((e) => console.warn("音频播放失败:", e));
    }
  } catch (e) {
    console.error(e);
    dialogueText.textContent = `（出错了:${e.message}）`;
  } finally {
    sendBtn.disabled = false;
    input.focus();
  }
}

// ===== 重置对话 =====
async function resetChat() {
  if (!confirm("清空对话历史?")) return;
  await fetch("/reset", { method: "POST" });
  dialogueText.textContent = "（对话已重置,重新开始吧）";
  switchEmotion("normal");
}

// ===== 事件绑定 =====
sendBtn.addEventListener("click", sendMessage);
resetBtn.addEventListener("click", resetChat);
input.addEventListener("keydown", (e) => {
  if (e.key === "Enter" && !e.shiftKey) {
    e.preventDefault();
    sendMessage();
  }
});

// 页面加载完默认 normal
switchEmotion("normal");
