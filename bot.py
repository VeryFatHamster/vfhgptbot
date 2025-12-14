import asyncio
import os
import base64
import tempfile
from pathlib import Path

from aiogram import Bot, Dispatcher, Router, F
from aiogram.types import Message
from aiogram.filters import CommandStart
from dotenv import load_dotenv
from openai import OpenAI

# ================== Загрузка .env ==================
env_path = Path(__file__).parent / ".env"
load_dotenv(dotenv_path=env_path)

BOT_TOKEN = os.getenv("BOT_TOKEN")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

# ================== Инициализация ==================
bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()
router = Router()
dp.include_router(router)

client = OpenAI(api_key=OPENAI_API_KEY)

# ================== Память диалога ==================
chat_history = {}
MAX_HISTORY = 10

SYSTEM_PROMPT = "Ты полезный ассистент. Всегда отвечай на русском языке."

# ================== Хендлеры ==================
@router.message(CommandStart())
async def start(message: Message):
    chat_history[message.chat.id] = []
    await message.answer(
        "Привет! 👋\n"
        "Я ChatGPT-бот 🤖\n"
        "Могу отвечать на текст и анализировать изображения."
    )


@router.message(F.text)
async def handle_text(message: Message):
    try:
        await bot.send_chat_action(message.chat.id, "typing")

        history = chat_history.setdefault(message.chat.id, [])
        history.append({"role": "user", "content": message.text})
        history[:] = history[-MAX_HISTORY:]

        messages = [
            {"role": "system", "content": SYSTEM_PROMPT},
            *history,
        ]

        response = client.responses.create(
            model="gpt-4.1-mini",
            input=messages,
            max_output_tokens=500,
        )

        answer = response.output_text
        await message.answer(answer)

        history.append({"role": "assistant", "content": answer})
        history[:] = history[-MAX_HISTORY:]

    except Exception as e:
        print(e)
        await message.answer("Ошибка при обработке текстового сообщения")


@router.message(F.photo)
async def handle_photo(message: Message):
    try:
        await bot.send_chat_action(message.chat.id, "typing")

        # Берём фото максимального качества
        photo = message.photo[-1]
        file = await bot.get_file(photo.file_id)

        # Скачиваем во временный файл
        with tempfile.NamedTemporaryFile(delete=False) as tmp:
            await bot.download_file(file.file_path, tmp)
            tmp_path = tmp.name

        with open(tmp_path, "rb") as f:
            image_bytes = f.read()

        os.remove(tmp_path)

        image_base64 = base64.b64encode(image_bytes).decode("utf-8")

        history = chat_history.setdefault(message.chat.id, [])

        prompt_text = (
            "На изображении может быть текст. "
            "Если текст есть — распознай его полностью. "
            "Затем кратко опиши изображение."
        )

        response = client.responses.create(
            model="gpt-4.1-mini",
            input=[
                {
                    "role": "user",
                    "content": [
                        {"type": "input_text", "text": prompt_text},
                        {
                            "type": "input_image",
                            "image_url": f"data:image/jpeg;base64,{image_base64}",
                        },
                    ],
                }
            ],
            max_output_tokens=500,
        )

        answer = response.output_text
        await message.answer(answer)

        history.append({"role": "assistant", "content": answer})
        history[:] = history[-MAX_HISTORY:]

    except Exception as e:
        print(e)
        await message.answer("Ошибка при анализе изображения")


# ================== Запуск ==================
async def main():
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
