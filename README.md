# 与乙骨忧太对话 · AI 多模态角色对话系统

基于大语言模型的虚拟角色实时对话 Demo,以《咒术回战》乙骨忧太为示例角色,
实现「LLM 对话 + 情绪识别 + 立绘演出 + 语音合成」一体化的沉浸式交互体验。

## ✨ 核心特性

- **角色化对话**:基于 Prompt Engineering 注入完整人设,LLM 输出符合角色性格的回复
- **情绪驱动立绘**:模型在回复中输出情绪标签(normal / happy / sad / shy / serious),前端动态切换对应立绘
- **TTS 语音合成**:通过 Edge-TTS 实时合成中文男声,角色「开口说话」
- **打字机演出**:文本逐字显示 + 立绘呼吸动画,营造 Galgame 演出感
- **多轮对话上下文**:维护对话历史,角色具备短期记忆

## 🛠 技术栈

| 层 | 技术 |
|---|---|
| 后端 | Python 3.10+ / FastAPI / Uvicorn |
| LLM | Google Gemini 2.0 Flash (OpenAI 兼容接口) |
| TTS | Microsoft Edge-TTS (zh-CN-YunxiNeural) |
| 前端 | 原生 HTML / CSS / JavaScript |
| 通信 | RESTful JSON API |

## 📁 项目结构

```
yuta_chat/
├── app.py              # FastAPI 后端
├── requirements.txt    # 依赖清单
├── prompts/
│   └── yuta.txt        # 角色人设 Prompt
└── static/
    ├── index.html      # 前端页面
    ├── style.css       # 样式
    ├── app.js          # 前端逻辑
    ├── images/         # 角色立绘(5 种情绪)
    └── audio/          # TTS 输出缓存
```

## 🚀 快速开始

### 1. 安装依赖

```bash
cd yuta_chat
python -m venv venv
# Windows
venv\Scripts\activate
# macOS/Linux
source venv/bin/activate

pip install -r requirements.txt
```

### 2. 配置 API Key

在 `yuta_chat/` 目录新建 `.env` 文件,内容:

```
GEMINI_API_KEY=你的key
```

获取 key:https://aistudio.google.com/apikey (Google 账号免费申请,Gemini 2.0 Flash 有充足免费额度)

### 3. 准备立绘

把 5 张图片放入 `static/images/`,命名严格匹配:

- `yuta_normal.png` / `yuta_happy.png` / `yuta_sad.png` / `yuta_shy.png` / `yuta_serious.png`

### 4. 启动

```bash
python app.py
```

浏览器打开 http://127.0.0.1:8000 即可对话。

## 🧠 核心实现思路

### 情绪识别 = 让 LLM 自己输出标签

传统做法是用一个情感分类模型(BERT 等)对回复做二次分类,但这增加了模型部署成本且会引入误差。

本项目采用 **Structured Output Prompting**:在 system prompt 中要求 LLM 直接以 JSON 格式输出 `{emotion, text}`,把情绪判断的责任交给 LLM 本身。优势:

- 零额外模型部署
- 情绪与文本语义天然对齐
- 容错处理:解析失败时降级为 normal

### 演出感的关键 = 多模态同步

收到回复后,前端**同时**触发三件事:

1. CSS class 切换 → 立绘交叉淡入淡出(0.4s)
2. 打字机效果 → 文字逐字呈现
3. `<audio>` 自动播放 → TTS 音频

三者并行,营造「角色正在说话」的真实感。

## 🔮 后续规划

- [ ] 集成 ASR,支持语音输入(Whisper / Vosk)
- [ ] 引入 Live2D 替换静态立绘,实现口型同步
- [ ] 长期记忆:接入向量数据库存储重要对话
- [ ] 视觉模态:摄像头输入 + 视觉理解 API,角色「看见」用户

## 📜 声明

本项目为学习目的的技术 Demo,角色形象版权归《咒术回战》原作者芥见下々及集英社所有,
请勿用于商业用途。
