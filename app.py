"""
乙骨忧太 AI 对话后端
- 接收用户消息
- 调用 智谱 GLM 生成带情绪标签的回复
- 调用 Edge-TTS 合成语音
- 返回 JSON: { emotion, text, audio_url }
"""
import os
import json
import uuid
import asyncio
from pathlib import Path
from typing import List, Dict

from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel
from openai import OpenAI
from dotenv import load_dotenv
import edge_tts

# ========== 初始化 ==========
load_dotenv()

BASE_DIR = Path(__file__).parent
AUDIO_DIR = BASE_DIR / "static" / "audio"
AUDIO_DIR.mkdir(parents=True, exist_ok=True)

API_KEY = os.getenv("ZHIPU_API_KEY")
if not API_KEY:
    raise RuntimeError("请在 .env 文件中设置 ZHIPU_API_KEY")

# 智谱 AI 提供 OpenAI 兼容接口,直接用 openai 库调
client = OpenAI(
    api_key=API_KEY,
    base_url="https://open.bigmodel.cn/api/paas/v4/",
)

# 模型名:GLM-4-Flash 完全免费,中文效果好,适合做角色扮演
MODEL_NAME = "glm-4-flash"

# 读取人设
SYSTEM_PROMPT = (BASE_DIR / "prompts" / "yuta.txt").read_text(encoding="utf-8")

# 中文男声(乙骨是男生),Edge-TTS 免费且无需 key
VOICE = "zh-CN-YunxiNeural"

# 简易内存对话历史(重启清空,够用)
chat_history: List[Dict[str, str]] = []
MAX_HISTORY = 20  # 只保留最近 20 轮,防止上下文爆炸

# ========== FastAPI ==========
app = FastAPI(title="Yuta Chat")


class ChatRequest(BaseModel):
    message: str


class ChatResponse(BaseModel):
    emotion: str
    text: str
    audio_url: str


def parse_llm_output(raw: str) -> Dict[str, str]:
    """解析模型返回的 JSON,容错处理"""
    raw = raw.strip()
    # 去掉可能的 markdown 代码块标记
    if raw.startswith("```"):
        raw = raw.split("```")[1]
        if raw.startswith("json"):
            raw = raw[4:]
        raw = raw.strip()
    try:
        data = json.loads(raw)
        emotion = data.get("emotion", "normal")
        text = data.get("text", "")
        if emotion not in {"normal", "happy", "sad", "shy", "serious"}:
            emotion = "normal"
        return {"emotion": emotion, "text": text}
    except json.JSONDecodeError:
        # 模型偶尔会犯傻,降级处理:整段文字当回复,情绪默认 normal
        return {"emotion": "normal", "text": raw}


async def synthesize_voice(text: str) -> str:
    """用 Edge-TTS 合成语音,返回前端可访问的 URL"""
    filename = f"{uuid.uuid4().hex}.mp3"
    filepath = AUDIO_DIR / filename
    communicate = edge_tts.Communicate(text, VOICE)
    await communicate.save(str(filepath))
    return f"/static/audio/{filename}"


@app.post("/chat", response_model=ChatResponse)
async def chat(req: ChatRequest):
    user_msg = req.message.strip()
    if not user_msg:
        raise HTTPException(status_code=400, detail="消息不能为空")

    # 拼接对话上下文
    messages = [{"role": "system", "content": SYSTEM_PROMPT}]
    messages.extend(chat_history[-MAX_HISTORY:])
    messages.append({"role": "user", "content": user_msg})

    # 调用 LLM
    try:
        completion = client.chat.completions.create(
            model=MODEL_NAME,
            messages=messages,
            temperature=0.8,
            max_tokens=200,
        )
        raw = completion.choices[0].message.content
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"LLM 调用失败: {e}")

    parsed = parse_llm_output(raw)

    # 写入历史(存原始 JSON,让模型保持格式记忆)
    chat_history.append({"role": "user", "content": user_msg})
    chat_history.append({"role": "assistant", "content": raw})

    # 合成语音
    try:
        audio_url = await synthesize_voice(parsed["text"])
    except Exception as e:
        # 语音失败不阻塞对话
        print(f"[TTS 失败] {e}")
        audio_url = ""

    return ChatResponse(
        emotion=parsed["emotion"],
        text=parsed["text"],
        audio_url=audio_url,
    )


@app.post("/reset")
async def reset():
    """清空对话历史"""
    chat_history.clear()
    return {"ok": True}


# 静态文件挂载(必须在路由之后)
app.mount("/static", StaticFiles(directory=str(BASE_DIR / "static")), name="static")


@app.get("/")
async def root():
    return FileResponse(str(BASE_DIR / "static" / "index.html"))


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)
