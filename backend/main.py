from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from openai import OpenAI
import os
import json
import re

app = FastAPI(title="AI翻译助手")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class TranslateRequest(BaseModel):
    text: str

class TranslateResponse(BaseModel):
    translation: str
    keywords: list[str]

def get_client():
    api_key = os.getenv("DEEPSEEK_API_KEY", "sk-5668da97cc2d4a758da2679d6271486c")
    base_url = os.getenv("DEEPSEEK_BASE_URL", "https://api.deepseek.com/v1")
    return OpenAI(api_key=api_key, base_url=base_url)

def parse_response(content: str) -> tuple[str, list[str]]:
    translation = ""
    keywords = []
    
    json_match = re.search(r'\{[^{}]*"translation"[^{}]*"keywords"[^{}]*\}', content, re.DOTALL)
    if json_match:
        try:
            data = json.loads(json_match.group())
            translation = data.get("translation", "")
            keywords = data.get("keywords", [])
        except json.JSONDecodeError:
            pass
    
    if not translation:
        lines = content.strip().split('\n')
        for line in lines:
            if line.startswith('翻译:') or line.startswith('Translation:'):
                translation = line.split(':', 1)[1].strip()
            elif line.startswith('关键词:') or line.startswith('Keywords:'):
                kw_str = line.split(':', 1)[1].strip()
                keywords = [k.strip() for k in kw_str.split(',') if k.strip()]
    
    if not translation:
        translation = content.strip()
    
    return translation, keywords

@app.post("/translate", response_model=TranslateResponse)
async def translate(request: TranslateRequest):
    if not request.text or not request.text.strip():
        raise HTTPException(status_code=400, detail="文本不能为空")

    try:
        client = get_client()

        prompt = prompt = f"""
请判断输入语言并翻译成另一种语言：

如果是中文 → 翻译成英文
如果是英文 → 翻译成中文

文本：
{request.text}

返回JSON：
{{
 "translation": "...",
 "keywords": ["...", "...", "..."]
}}

只返回JSON
"""

        response = client.chat.completions.create(
            model=os.getenv("MODEL_NAME", "deepseek-chat"),
            messages=[
                {"role": "system", "content": "你是一个专业的翻译助手，擅长中英翻译。"},
                {"role": "user", "content": prompt}
            ],
            temperature=0.3,
            max_tokens=1000
        )

        content = response.choices[0].message.content
        translation, keywords = parse_response(content)

        return TranslateResponse(translation=translation, keywords=keywords)

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"翻译失败: {str(e)}")



@app.post("/translate", response_model=TranslateResponse)
async def translate(request: TranslateRequest):

    if not request.text.strip():
        raise HTTPException(status_code=400, detail="文本不能为空")

    try:
        client = get_client()

        if request.target_lang == "zh":
            instruction = "请将以下英文翻译成中文，并提取3个关键词"
        else:
            instruction = "请将以下中文翻译成英文，并提取3个关键词"

        prompt = f"""{instruction}

文本：{request.text}

请以JSON格式返回：
{{
    "translation": "翻译结果",
    "keywords": ["关键词1", "关键词2", "关键词3"]
}}

只返回JSON，不要其他内容。
"""

        response = client.chat.completions.create(
            model=os.getenv("MODEL_NAME", "deepseek-chat"),
            messages=[
                {"role": "system", "content": "你是专业的翻译助手"},
                {"role": "user", "content": prompt}
            ],
            temperature=0.3
        )

        content = response.choices[0].message.content
        translation, keywords = parse_response(content)

        return TranslateResponse(
            translation=translation,
            keywords=keywords
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"翻译失败: {str(e)}")

@app.get("/")
async def root():
    return {"message": "AI翻译助手API已启动", "status": "ok"}

@app.get("/health")
async def health():
    return {"status": "healthy"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="localhost", port=8088)
