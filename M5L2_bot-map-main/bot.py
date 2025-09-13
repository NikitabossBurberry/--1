import logging
from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes, MessageHandler, filters
import logic
import os

# Настройка логирования
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# Токен бота (замените на ваш токен)
BOT_TOKEN = "YOUR_BOT_TOKEN_HERE"

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик команды /start"""
    welcome_text = """
    🗺️ Добро пожаловать в бот-картограф! 🗺️

    Доступные команды:
    /start - Начать работу с ботом
    /help - Показать справку
    /map <город> - Показать карту с указанным городом
    /all_cities - Показать карту со всеми городами из базы
    /cities_list - Показать список всех городов в базе
    
    Просто напишите название города, и я покажу его на карте!
    """
    await update.message.reply_text(welcome_text)

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик команды /help"""
    help_text = """
    📍 Как пользоваться ботом:
    
    • Отправьте название города (например: "Москва")
    • Используйте команду /map <город> для поиска города
    • /all_cities - посмотреть все города из базы данных
    • /cities_list - список всех доступных городов
    
    Бот использует OpenStreetMap для поиска координат.
    """
    await update.message.reply_text(help_text)

async def show_city_map(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Показать карту с конкретным городом"""
    if not context.args:
        await update.message.reply_text("Пожалуйста, укажите название города после команды.\nПример: /map Москва")
        return
    
    city_name = " ".join(context.args)
    await update.message.reply_text(f"🔍 Ищу город: {city_name}...")
    
    try:
        # Создаем карту с городом
        m = logic.create_graph(city_name=city_name)
        map_file = logic.save_map(m, f"map_{city_name}.html")
        
        if map_file:
            # Отправляем карту как документ
            with open(map_file, 'rb') as f:
                await update.message.reply_document(
                    document=f,
                    caption=f"🗺️ Карта с городом: {city_name}",
                    filename=f"map_{city_name}.html"
                )
            # Удаляем временный файл
            os.remove(map_file)
        else:
            await update.message.reply_text("❌ Не удалось создать карту. Попробуйте позже.")
            
    except Exception as e:
        logger.error(f"Ошибка при создании карты: {e}")
        await update.message.reply_text("❌ Произошла ошибка при обработке запроса.")

async def show_all_cities(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Показать карту со всеми городами"""
    await update.message.reply_text("🌍 Создаю карту со всеми городами...")
    
    try:
        # Создаем карту со всеми городами
        m = logic.create_graph(all_cities=True)
        map_file = logic.save_map(m, "all_cities_map.html")
        
        if map_file:
            # Отправляем карту как документ
            with open(map_file, 'rb') as f:
                await update.message.reply_document(
                    document=f,
                    caption="🌍 Карта со всеми городами из базы данных",
                    filename="all_cities_map.html"
                )
            # Удаляем временный файл
            os.remove(map_file)
        else:
            await update.message.reply_text("❌ Не удалось создать карту. Проверьте наличие файла cities.csv")
            
    except Exception as e:
        logger.error(f"Ошибка при создании карты всех городов: {e}")
        await update.message.reply_text("❌ Произошла ошибка при создании карты.")

async def show_cities_list(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Показать список всех городов в базе"""
    try:
        import pandas as pd
        cities_df = pd.read_csv('cities.csv')
        cities_list = "\n".join([f"• {city}" for city in cities_df['city'].tolist()])
        
        await update.message.reply_text(
            f"📋 Список городов в базе данных:\n\n{cities_list}\n\nВсего городов: {len(cities_df)}"
        )
    except FileNotFoundError:
        await update.message.reply_text("❌ Файл с городами не найден. Создайте файл cities.csv")
    except Exception as e:
        logger.error(f"Ошибка при чтении списка городов: {e}")
        await update.message.reply_text("❌ Ошибка при чтении списка городов.")

async def handle_city_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик сообщений с названиями городов"""
    city_name = update.message.text.strip()
    
    if len(city_name) < 2:
        await update.message.reply_text("Пожалуйста, введите корректное название города.")
        return
    
    await update.message.reply_text(f"🔍 Ищу город: {city_name}...")
    
    try:
        # Создаем карту с городом
        m = logic.create_graph(city_name=city_name)
        map_file = logic.save_map(m, f"map_{city_name}.html")
        
        if map_file:
            # Отправляем карту как документ
            with open(map_file, 'rb') as f:
                await update.message.reply_document(
                    document=f,
                    caption=f"🗺️ Карта с городом: {city_name}",
                    filename=f"map_{city_name}.html"
                )
            # Удаляем временный файл
            os.remove(map_file)
        else:
            await update.message.reply_text(f"❌ Город '{city_name}' не найден или произошла ошибка.")
            
    except Exception as e:
        logger.error(f"Ошибка при обработке города {city_name}: {e}")
        await update.message.reply_text("❌ Произошла ошибка при обработке запроса.")

def main():
    """Основная функция запуска бота"""
    # Создаем Application
    application = Application.builder().token(BOT_TOKEN).build()
    
    # Добавляем обработчики команд
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("help", help_command))
    application.add_handler(CommandHandler("map", show_city_map))
    application.add_handler(CommandHandler("all_cities", show_all_cities))
    application.add_handler(CommandHandler("cities_list", show_cities_list))
    
    # Добавляем обработчик текстовых сообщений (для прямого ввода городов)
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_city_message))
    
    # Запускаем бота
    logger.info("Бот запущен...")
    application.run_polling()

if __name__ == "__main__":
    main()
