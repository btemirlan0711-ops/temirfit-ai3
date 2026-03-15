import sys
import io
import json
from groq import Groq
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import uvicorn

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

client = Groq(api_key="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")

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

class UserData(BaseModel):
    weight: int
    goal: str

@app.post("/generate-plan")
async def get_meal_plan(data: UserData):
    goal_map = {
        "lose": "похудение",
        "maintain": "поддержание веса",
        "gain": "набор мышечной массы"
    }
    
    prompt = f"""
    Ты - профессиональный диетолог. Составь план питания на 1 день для человека весом {data.weight} кг.
    Цель: {goal_map.get(data.goal)}. Язык: Русский.
    
    Верни ответ СТРОГО в формате JSON:
    {{
        "calories": "число ккал",
        "meals": [
            {{
                "type": "Завтрак",
                "name": "Название",
                "time": "время",
                "kcal": "ккал",
                "ing": ["ингредиент 1", "ингредиент 2"],
                "step": "инструкция по шагам"
            }},
            {{ "type": "Обед", "name": "...", "time": "...", "kcal": "...", "ing": [], "step": "" }},
            {{ "type": "Ужин", "name": "...", "time": "...", "kcal": "...", "ing": [], "step": "" }}
        ]
    }}
    """
    
    try:
        chat_completion = client.chat.completions.create(
            messages=[{"role": "user", "content": prompt}],
            model="llama-3.3-70b-versatile", 
            response_format={"type": "json_object"}
        )
        return json.loads(chat_completion.choices[0].message.content)
    except Exception as e:
        print(f"Ошибка: {e}")
        return {"error": str(e)}

if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8000)