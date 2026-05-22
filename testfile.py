from vkbottle.bot import Bot, Message
import re
 

import asyncio
from vkbottle import Bot, BaseStateGroup
from vkbottle.bot import Message
import aiosqlite


bot = Bot(token="vk1.a.cVKorqoClkXaiFQij-sERXobfbGNdk87IPmMgbKyEzOhCFTNWOkBl_Ej5x_opQN1N1zAyUuUJwhvf9PmOj1xXRVXWCkh36UQIcGMFKA8474C6x2ZhiweltV0VVkv1A-M4UnB4B4XhcYF4AUIitKMfSJHU5z3v_aMb8bUHyI7vxm1qTzz-_dEH8alTZu930EFdc_BIMuwaOej3l0I87olPA")

# Группа состояний для опроса
class SurveyStates(BaseStateGroup):
    NAME = 1
    AGE = 2
    COLOR = 3

# База данных для хранения ответов
DB_PATH = "survey.db"

async def init_db():
    """Инициализация базы данных"""
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute('''
            CREATE TABLE IF NOT EXISTS survey_answers (
                user_id INTEGER PRIMARY KEY,
                name TEXT,
                age TEXT,
                color TEXT
            )
        ''')
        await db.commit()

async def save_answer(user_id: int, field: str, value: str):
    """Сохранение ответа пользователя в БД"""
    async with aiosqlite.connect(DB_PATH) as db:
        # Проверяем, есть ли запись для пользователя
        cursor = await db.execute(
            "SELECT 1 FROM surveyanswers WHERE user_id = ?", (user_id,)
        )
        exists = await cursor.fetchone()

        if exists:
            # Обновляем существующую запись
            await db.execute(
                f"UPDATE surveyanswers SET {field} = ? WHERE user_id = ?",
                (value, user_id)
            )
        else:
            # Создаём новую запись (сначала заполняем все поля NULL)
            await db.execute(
                "INSERT INTO surveyanswers (user_id, name, age, color) VALUES (?, NULL, NULL, NULL)",
                (user_id,)
            )
            # Затем обновляем нужное поле
            await db.execute(
                f"UPDATE surveyanswers SET {field} = ? WHERE user_id = ?",
                (value, user_id)
            )
        await db.commit()

async def get_user_answers(user_id: int) -> dict:
    """Получение всех ответов пользователя"""
    async with aiosqlite.connect(DB_PATH) as db:
        cursor = await db.execute(
            "SELECT name, age, color FROM surveyanswers WHERE user_id = ?",
            (user_id,)
        )
        result = await cursor.fetchone()
        if result:
            return {
                "name": result[0],
                "age": result[1],
                "color": result[2]
            }
        return {}

@bot.on.message(text="/survey")
async def start_survey(message: Message):
    """Начало опроса — первый вопрос"""
    await bot.state_dispenser.set(message.from_id, SurveyStates.NAME)
    await message.answer("Как тебя зовут?")

@bot.on.message(state=SurveyStates.NAME)
async def handle_name(message: Message):
    """Обработка имени и переход к следующему вопросу"""
    user_id = message.from_id
    name = message.text

    # Сохраняем имя
    await save_answer(user_id, "name", name)

    # Переходим к следующему состоянию
    await bot.state_dispenser.set(user_id, SurveyStates.AGE)
    await message.answer("Сколько тебе лет?")

@bot.on.message(state=SurveyStates.AGE)
async def handle_age(message: Message):
    """Обработка возраста и переход к последнему вопросу"""
    user_id = message.from_id
    age = message.text

    # Сохраняем возраст
    await save_answer(user_id, "age", age)

    # Переходим к последнему состоянию
    await bot.state_dispenser.set(user_id, SurveyStates.COLOR)
    await message.answer("Твой любимый цвет?")

@bot.on.message(state=SurveyStates.COLOR)
async def handle_color(message: Message):
    """Обработка цвета и вывод сводки"""
    user_id = message.from_id
    color = message.text

    # Сохраняем цвет
    await save_answer(user_id, "color", color)

    # Получаем все ответы пользователя
    answers = await get_user_answers(user_id)

    # Формируем сводку
    summary = (
        "📋 Сводка опроса:\n"
        f"• Имя: {answers['name']}\n"
        f"• Возраст: {answers['age']}\n"
        f"• Любимый цвет: {answers['color']}"
    )

    # Сбрасываем состояние
    await bot.state_dispenser.delete(user_id)

    await message.answer(summary)

async def main():
    """Основная функция"""
    # Инициализируем базу данных
    await init_db()
    # Запускаем бота
    await bot.run_polling()

if __name__ == "__main__":
    asyncio.run(main())