import os
import asyncio
from dotenv import load_dotenv
from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import Command
import yt_dlp
from aiogram.types import FSInputFile

load_dotenv()
API_TOKEN = os.getenv("BOT_TOKEN")
bot = Bot(token=API_TOKEN)
dp = Dispatcher()
os.makedirs("downloads", exist_ok=True)


def download_video(url):
    ydl_opts = {
        "format": "best",
        "outtmpl": "downloads/%(title)s.%(ext)s",
    }
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(url, download=True)
        return ydl.prepare_filename(info)


@dp.message(Command("start"))
async def cmd_start(message: types.Message):
    await message.answer(
        "Привет! Я могу скачать видео из Интернета. Пришли мне ссылку на него"
    )


@dp.message(F.text.contains("http"))  # Ловим всё, где есть ссылка
async def handle_video(message: types.Message):
    url = message.text
    await message.answer("Начинаю загрузку... ⏳ Это может занять минуту.")
    try:
        # 1. Запускаем "грузчика"
        file_path = download_video(url)
        # 2. Упаковываем файл в специальный "конверт"
        video_file = FSInputFile(file_path)
        # 3. Отправляем именно ВИДЕО, а не текст
        await message.answer_video(video_file, caption="Твое видео готово! ✨")
        # 4. (Бонус) Удаляем файл с компьютера, чтобы не занимал место
        os.remove(file_path)
    except Exception as e:
        await message.answer(f"Ошибка при скачивании: {e}")


async def main():
    print("Бот запущен и готов! (Февраль 2026)")
    await dp.start_polling(bot)


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except (KeyboardInterrupt, SystemExit):
        print("Бот выключен")
