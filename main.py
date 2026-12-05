import os
from fastapi import FastAPI, Request
import requests

app = FastAPI()

DEEPSEEK_API_URL = "https://api.deepseek.com/v1/chat/completions"
DEEPSEEK_API_KEY = os.getenv("DEEPSEEK_API_KEY")

@app.post("/")
async def main(request: Request):
    body = await request.json()
    
    # Защита от служебных запросов Алисы (ping), в которых нет поля request
    if "request" not in body:
        return {"response": {"text": "Я на связи.", "end_session": False}, "version": "1.0"}
        
    user_text = body["request"]["original_utterance"]

    # Запрос к DeepSeek
    response = requests.post(
        DEEPSEEK_API_URL,
        headers={"Authorization": f"Bearer {DEEPSEEK_API_KEY}"},
        json={
            "model": "deepseek-chat",
            "messages": [{"role": "user", "content": user_text}],
        }
    )
    
    response_json = response.json()
    
    # --- ЗАЩИТА: Проверяем, не вернул ли DeepSeek ошибку вместо ответа ---
    if "error" in response_json:
        print(f"API Error: {response_json['error']}")
        return {
            "response": {
                "text": "Прости, у меня сейчас проблемы с связью. Попробуй позже.",
                "end_session": False
            },
            "version": "1.0"
        }
        
    # Если ошибки нет, пытаемся взять ответ из choices
    try:
        answer = response_json['choices'][0]['message']['content'][:5000]
    except KeyError:
        # Если choices вдруг нет (хотя мы уже проверили), выдаем ошибку
        return {
            "response": {"text": "Ошибка в формате ответа.", "end_session": False},
            "version": "1.0"
        }

    # Возвращаем ответ Алисе
    return {
        "version": "1.0",
        "session": body.get("session", {}),
        "response": {
            "end_session": False,
            "text": answer
        }
    }
