# AI翻译助手

一个基于大模型API的中译英翻译助手，包含后端API和Web前端界面。

## 项目结构

```
AI翻译/
├── backend/          # FastAPI后端
│   ├── main.py       # 主程序
│   ├── requirements.txt
│   └── .env.example
└── frontend/         # 前端
    ├── lib/          # Flutter代码
    ├── web/          # Web页面
    └── pubspec.yaml
```

## 快速开始

### 1. 配置后端

```bash
cd backend

# 安装依赖
pip install -r requirements.txt

# 复制环境变量文件并配置API密钥
copy .env.example .env
# 编辑.env文件，填入你的API密钥

# 启动后端服务
python main.py
```

后端将在 http://localhost:8000 启动

### 2. 使用Web前端

直接用浏览器打开 `frontend/web/index.html` 文件即可使用。

## API接口

### POST /translate

请求:
```json
{
  "text": "要翻译的中文内容"
}
```

响应:
```json
{
  "translation": "英文翻译结果",
  "keywords": ["关键词1", "关键词2", "关键词3"]
}
```

## 环境变量配置

在 `backend/.env` 文件中配置:

- `DEEPSEEK_API_KEY`: DeepSeek API密钥
- `DEEPSEEK_BASE_URL`: API基础URL (默认: https://api.deepseek.com/v1)
- `MODEL_NAME`: 模型名称 (默认: deepseek-chat)

获取API密钥: https://platform.deepseek.com/
