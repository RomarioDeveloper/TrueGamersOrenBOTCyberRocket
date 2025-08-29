import asyncio
import logging
import re
from datetime import datetime, timedelta
import pytz
from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton, BotCommand
import os
from dotenv import load_dotenv

# Загружаем переменные окружения
load_dotenv()

# Настройка логирования
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Конфигурация
BOT_TOKEN = os.getenv('TELEGRAM_BOT_TOKEN')
SUPPORT_GROUP_ID = os.getenv('SUPPORT_GROUP_ID', '-1002682199203')
ADMIN_IDS = os.getenv('ADMIN_IDS', '882958914').split(',')
BOOKING_TOPIC_ID = int(os.getenv('BOOKING_TOPIC_ID', '102'))
REVIEWS_TOPIC_ID = int(os.getenv('REVIEWS_TOPIC_ID', '103'))
MESSAGES_TOPIC_ID = int(os.getenv('MESSAGES_TOPIC_ID', '153'))
STATISTICS_TOPIC_ID = int(os.getenv('STATISTICS_TOPIC_ID', '104'))
CONTROL_TOPIC_ID = int(os.getenv('CONTROL_TOPIC_ID', '105'))

# Создаем бота и диспетчер
bot = Bot(token=BOT_TOKEN)
storage = MemoryStorage()
dp = Dispatcher(storage=storage)

# Состояния для бронирования
class BookingStates(StatesGroup):
    waiting_date = State()
    waiting_time_duration = State()
    waiting_computers = State()
    waiting_zone = State()
    waiting_phone = State()

# Состояния для отзывов
class ReviewStates(StatesGroup):
    waiting_rating = State()
    waiting_phone = State()
    waiting_screenshot = State()
    waiting_comment = State()
    waiting_feedback_phone = State()

# Состояния для поддержки
class SupportStates(StatesGroup):
    active = State()

# Зоны клуба
ZONES = [
    {'id': 'ps5', 'name': 'PS5', 'price': 15},
    {'id': 'normal', 'name': 'NORMAL', 'price': 5},
    {'id': 'vip', 'name': 'VIP', 'price': 10},
    {'id': 'bootcamp_trio', 'name': 'BOOTCAMP TRIO', 'price': 12},
    {'id': 'bootcamp_duo', 'name': 'BOOTCAMP DUO', 'price': 14}
]

# Данные пользователей
user_data = {}

# Счетчик фотографий контроля порядка
control_photos_today = {
    'count': 0,
    'date': datetime.now().date()
}

# Статистика бота
statistics = {
    'total_users': set(),  # Все пользователи
    'daily_users': set(),  # Новые пользователи за день
    'positive_reviews': 0,  # Всего позитивных отзывов
    'negative_reviews': 0,  # Всего негативных отзывов
    'daily_positive': 0,    # Позитивных за день
    'daily_negative': 0,    # Негативных за день
    'screenshots_sent': 0,  # Отправлено скриншотов
    'bookings_made': 0,     # Сделано бронирований
    'total_rating_sum': 0,  # Сумма всех оценок
    'total_ratings_count': 0,  # Количество оценок
    'last_reset': datetime.now().date()  # Дата последнего сброса дневной статистики
}

# Главное меню
def get_main_menu():
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text='🎮 Забронировать', callback_data='booking'),
            InlineKeyboardButton(text='⭐ Оставить отзыв', callback_data='review')
        ],
        [
            InlineKeyboardButton(text='🔔 Написать Администратору', callback_data='support')
        ],
        [
            InlineKeyboardButton(text='✅ Скачайте наше приложение', url='https://onelink.to/t8sxa4')
        ],
        [
            InlineKeyboardButton(text='❗ Правила | FAQ', callback_data='rules')
        ]
    ])
    return keyboard

# Календарь
def get_calendar(year, month):
    keyboard = []
    current_date = datetime.now()
    calendar_date = datetime(year, month, 1)
    
    # Дни недели
    weekdays = ['Пн', 'Вт', 'Ср', 'Чт', 'Пт', 'Сб', 'Вс']
    keyboard.append([InlineKeyboardButton(text=day, callback_data='empty') for day in weekdays])
    
    # Дни месяца
    days_in_month = (calendar_date.replace(month=month % 12 + 1, day=1) - timedelta(days=1)).day
    first_weekday = calendar_date.weekday()
    
    row = []
    # Пустые ячейки для выравнивания
    for _ in range(first_weekday):
        row.append(InlineKeyboardButton(text=' ', callback_data='empty'))
    
    # Дни месяца
    for day in range(1, days_in_month + 1):
        date_str = f"{day:02d}.{month:02d}.{year}"
        if datetime(year, month, day) >= current_date:
            row.append(InlineKeyboardButton(text=str(day), callback_data=f'select_date:{date_str}'))
        else:
            row.append(InlineKeyboardButton(text=' ', callback_data='empty'))
        
        if len(row) == 7:
            keyboard.append(row)
            row = []
    
    if row:
        keyboard.append(row)
    
    # Навигация
    nav_row = []
    prev_month = calendar_date.replace(month=month - 1 if month > 1 else 12)
    next_month = calendar_date.replace(month=month + 1 if month < 12 else 1)
    
    if prev_month >= current_date.replace(day=1):
        nav_row.append(InlineKeyboardButton(text='◀️', callback_data=f'calendar:{prev_month.year}:{prev_month.month}'))
    
    nav_row.append(InlineKeyboardButton(text=f'{calendar_date.strftime("%B %Y")}', callback_data='empty'))
    
    if next_month >= current_date.replace(day=1):
        nav_row.append(InlineKeyboardButton(text='▶️', callback_data=f'calendar:{next_month.year}:{next_month.month}'))
    
    keyboard.append(nav_row)
    return InlineKeyboardMarkup(inline_keyboard=keyboard)

# Функции для работы со статистикой
def add_user_to_statistics(user_id):
    """Добавляет пользователя в статистику"""
    if user_id not in statistics['total_users']:
        statistics['total_users'].add(user_id)
        statistics['daily_users'].add(user_id)

def add_review_to_statistics(rating):
    """Добавляет отзыв в статистику"""
    statistics['total_rating_sum'] += rating
    statistics['total_ratings_count'] += 1
    
    if rating >= 4:
        statistics['positive_reviews'] += 1
        statistics['daily_positive'] += 1
    else:
        statistics['negative_reviews'] += 1
        statistics['daily_negative'] += 1

def add_screenshot_to_statistics():
    """Добавляет отправку скриншота в статистику"""
    statistics['screenshots_sent'] += 1

def add_booking_to_statistics():
    """Добавляет бронирование в статистику"""
    statistics['bookings_made'] += 1

def reset_daily_statistics():
    """Сбрасывает дневную статистику"""
    statistics['daily_users'].clear()
    statistics['daily_positive'] = 0
    statistics['daily_negative'] = 0
    statistics['last_reset'] = datetime.now().date()

def get_average_rating():
    """Возвращает средний балл"""
    if statistics['total_ratings_count'] == 0:
        return 0.0
    return round(statistics['total_rating_sum'] / statistics['total_ratings_count'], 1)

async def send_daily_report():
    """Отправляет ежедневный отчет"""
    # Проверяем, нужно ли сбросить дневную статистику
    today = datetime.now().date()
    if statistics['last_reset'] != today:
        reset_daily_statistics()
    
    report_text = f"""✅ Отчет

— подписчиков за день: {len(statistics['daily_users'])}
— подписчиков всего: {len(statistics['total_users'])}

— {statistics['positive_reviews']} перешли в позитив
— {statistics['negative_reviews']} перешли в негатив

— {get_average_rating()} средний балл за все время

— {statistics['daily_positive']} перешли в позитив сегодня
— {statistics['daily_negative']} перешли в негатив сегодня

— {statistics['screenshots_sent']} отправили скрин отзыва

— {statistics['bookings_made']} бронировали посещения"""

    try:
        # Пытаемся отправить в топик статистики
        try:
            await bot.send_message(
                SUPPORT_GROUP_ID,
                report_text,
                message_thread_id=STATISTICS_TOPIC_ID
            )
        except Exception as topic_error:
            logger.warning(f"Не удалось отправить в топик {STATISTICS_TOPIC_ID}, отправляем без топика: {topic_error}")
            await bot.send_message(
                SUPPORT_GROUP_ID,
                report_text
            )
        
        logger.info("Ежедневный отчет отправлен")
        
        # Сбрасываем дневную статистику после отправки отчета
        reset_daily_statistics()
        
    except Exception as e:
        logger.error(f"Ошибка отправки ежедневного отчета: {e}")

# Обработчик команды /start
@dp.message(Command("start"))
async def cmd_start(message: types.Message):
    user_name = message.from_user.first_name
    welcome_text = f"{user_name}, это основное меню бота True Gamers\n\nС помощью бота вы можете принять участие в розыгрыше, оставить отзыв, забронировать ПК и написать администратору."
    
    # Добавляем пользователя в статистику
    add_user_to_statistics(message.from_user.id)
    
    await message.answer(welcome_text, reply_markup=get_main_menu())

# Обработчик команды /menu - показывает главное меню
@dp.message(Command("menu"))
async def cmd_menu(message: types.Message):
    user_name = message.from_user.first_name
    welcome_text = f"{user_name}, это основное меню бота True Gamers\n\nС помощью бота вы можете принять участие в розыгрыше, оставить отзыв, забронировать ПК и написать администратору."
    
    await message.answer(welcome_text, reply_markup=get_main_menu())

# Обработчик команды /help - показывает справку
@dp.message(Command("help"))
async def cmd_help(message: types.Message):
    help_text = """🤖 Справка по боту True Gamers

🎮 Доступные команды:
• /start - Главное меню бота
• /menu - Быстрый доступ к главному меню
• /help - Эта справка

📋 Функции бота:
• 🎮 Забронировать компьютер в клубе
• ⭐ Оставить отзыв и получить бонус
• 🔔 Написать администратору
• ❗ Посмотреть правила клуба

💡 Подсказки:
• Используйте /menu для быстрого доступа к основным функциям
• Все кнопки интерактивны - просто нажимайте на них
• В любой момент можете вернуться в меню командой /menu

Приятной игры! 🎯"""
    
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text='⬅️ Вернуться в Меню', callback_data='back_to_menu')
        ]
    ])
    
    await message.answer(help_text, reply_markup=keyboard)

# Команда для проверки контроля порядка (только для админов)
@dp.message(Command("check_control"))
async def cmd_check_control(message: types.Message):
    user_id = str(message.from_user.id)
    if user_id not in ADMIN_IDS:
        await message.answer("❌ У вас нет прав для выполнения этой команды.")
        return
    
    # Выполняем проверку контроля порядка
    await check_control_order()
    await message.answer("✅ Проверка контроля порядка выполнена!")

# Команда для получения статистики фотографий контроля (только для админов)
@dp.message(Command("control_stats"))
async def cmd_control_stats(message: types.Message):
    user_id = str(message.from_user.id)
    if user_id not in ADMIN_IDS:
        await message.answer("❌ У вас нет прав для выполнения этой команды.")
        return
    
    photo_count = get_control_photos_count()
    stats_text = f"📊 Статистика контроля порядка\n\n📸 Фотографий сегодня: {photo_count}/6\n📅 Дата: {control_photos_today['date']}"
    
    await message.answer(stats_text)

# Обработчик callback query
@dp.callback_query()
async def handle_callback(callback: types.CallbackQuery, state: FSMContext):
    data = callback.data
    
    if data == 'empty':
        await callback.answer()
        return
    
    if data == 'back_to_menu':
        await callback.message.answer(
            f"{callback.from_user.first_name}, это основное меню бота True Gamers\n\nС помощью бота вы можете принять участие в розыгрыше, оставить отзыв, забронировать ПК и написать администратору.",
            reply_markup=get_main_menu()
        )
        return
    
    if data == 'booking':
        await start_booking(callback.message, callback.from_user)
        return
    
    if data == 'review':
        await start_review(callback.message, callback.from_user)
        return
    
    if data == 'support':
        await start_support(callback.message, callback.from_user, state)
        return
    

    
    if data == 'rules':
        await show_rules(callback.message)
        return
    
    # Обработка календаря
    if data.startswith('calendar:'):
        _, year, month = data.split(':')
        await show_calendar(callback.message, int(year), int(month))
        return
    
    # Обработка выбора даты
    if data.startswith('select_date:'):
        date_str = data.split(':')[1]
        await select_date(callback.message, callback.from_user, date_str, state)
        return
    
    # Обработка выбора зоны
    if data.startswith('zone:'):
        zone_id = data.split(':')[1]
        await select_zone(callback.message, callback.from_user, zone_id, state)
        return
    
    # Обработка оценки отзыва
    if data.startswith('rating:'):
        rating = int(data.split(':')[1])
        await handle_rating(callback.message, callback.from_user, rating, state)
        return
    
    # Обработка "Ответить позже"
    if data == 'review_later':
        await callback.message.answer(
            "👋 Хорошо! Вы всегда можете оставить отзыв позже, вернувшись в главное меню.",
            reply_markup=InlineKeyboardMarkup(inline_keyboard=[
                [InlineKeyboardButton(text='⬅️ Вернуться в Меню', callback_data='back_to_menu')]
            ])
        )
        return
    
    # Обработка отправки скриншота
    if data == 'send_screenshot':
        await state.set_state(ReviewStates.waiting_phone)
        await callback.message.answer(
            "📱 Для получения бонуса укажите номер телефона, на котором установлено приложение Langame:"
        )
        return
    
    # Обработка одобрения бронирования
    if data.startswith('approve_booking:'):
        user_id = int(data.split(':')[1])
        await approve_booking(callback.message, user_id)
        return
    
    # Обработка отклонения бронирования
    if data.startswith('reject_booking:'):
        user_id = int(data.split(':')[1])
        await reject_booking(callback.message, user_id)
        return
    
    # Обработка уже одобренных/отклоненных заявок
    if data in ['already_approved', 'already_rejected']:
        await callback.answer("Эта заявка уже обработана!")
        return
    
    # Убрано: обработка команды ответа администратора (теперь через reply)
    
    # Обработка одобрения отзыва
    if data.startswith('approve_review:'):
        user_id = int(data.split(':')[1])
        await approve_review(callback.message, user_id)
        return
    
    # Обработка отклонения отзыва
    if data.startswith('reject_review:'):
        user_id = int(data.split(':')[1])
        await reject_review(callback.message, user_id)
        return
    
    # Обработка завершения диалога поддержки
    if data == 'end_support':
        await state.clear()
        await callback.message.answer("🔒 Вы завершили диалог с администратором. Возвращайтесь в главное меню!", 
                                    reply_markup=get_main_menu())
        return

# Начало бронирования
async def start_booking(message: types.Message, user: types.User):
    logger.info(f"Начинаем процесс бронирования для пользователя {user.id}")
    
    current_date = datetime.now()
    keyboard = get_calendar(current_date.year, current_date.month)
    
    # Отправляем новое сообщение вместо редактирования
    await message.answer(
        "Ответьте на вопросы бота, чтобы забронировать посещение клуба\n\nНа какой день хотите забронировать компьютер?",
        reply_markup=keyboard
    )

# Показать календарь
async def show_calendar(message: types.Message, year: int, month: int):
    keyboard = get_calendar(year, month)
    await message.edit_reply_markup(reply_markup=keyboard)

# Выбор даты
async def select_date(message: types.Message, user: types.User, date_str: str, state: FSMContext):
    logger.info(f"Пользователь {user.id} выбрал дату: {date_str}")
    
    await state.update_data(date=date_str)
    await state.set_state(BookingStates.waiting_time_duration)
    
    # Отправляем новое сообщение
    await message.answer(
        "Напишите во сколько хотите начать игру и сколько часов продолжать\n\nНапример: с 14:00 на 3 часа"
    )

# Выбор зоны
async def select_zone(message: types.Message, user: types.User, zone_id: str, state: FSMContext):
    await state.update_data(zone=zone_id)
    await state.set_state(BookingStates.waiting_phone)
    
    # Отправляем новое сообщение
    await message.answer(
        "Для подтверждения бронирования напишите номер телефона"
    )

# Начало отзыва
async def start_review(message: types.Message, user: types.User):
    user_name = user.first_name
    
    review_text = f"{user_name}, мы собираем обратную связь, чтобы оказывать нашим клиентам сервис высокого уровня. Учтем ваше мнение и сделаем пребывание в клубе еще лучше 🎁 А Вам за отзыв — бонус!\n\nОцените от 1 до 5 насколько вы довольны качеством оказанных услуг, где 1 – совершенно недовольны, а 5 – полностью довольны!"
    
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text='1', callback_data='rating:1'),
            InlineKeyboardButton(text='2', callback_data='rating:2'),
            InlineKeyboardButton(text='3', callback_data='rating:3'),
            InlineKeyboardButton(text='4', callback_data='rating:4'),
            InlineKeyboardButton(text='5', callback_data='rating:5')
        ],
        [
            InlineKeyboardButton(text='Ответить позже', callback_data='review_later')
        ]
    ])
    
    # Отправляем новое сообщение
    await message.answer(review_text, reply_markup=keyboard)

# Обработка оценки
async def handle_rating(message: types.Message, user: types.User, rating: int, state: FSMContext):
    await state.update_data(rating=rating)
    
    # Добавляем отзыв в статистику
    add_review_to_statistics(rating)
    
    if rating >= 4:
        # Позитивный отзыв (4-5 баллов)
        rating_text = f"{user.first_name}, здорово, что Вам все понравилось 👋 В благодарность за отзыв мы подарим вам 100 бонусов\n\nЧтобы получить бонус, напишите отзыв на Яндекс Картах или 2ГИС 👇\n\nПосле того, как разместите отзыв, возвращайтесь и нажмите кнопку «отправить скриншот», чтобы получить свой бонус.\n\nP.S.: Обязательно сделайте скриншот отзыва ❌ Он понадобится, чтобы получить подарок."
        
        keyboard = InlineKeyboardMarkup(inline_keyboard=[
            [
                InlineKeyboardButton(text='📍 Яндекс Карты', url='https://yandex.ru/maps/org/true_gamers/145368534209?si=r04jrv6m29qfttgcvmb1j0j6tw')
            ],
            [
                InlineKeyboardButton(text='📍 2ГИС', url='https://2gis.ru/orenburg/geo/70000001088081894')
            ],
            [
                InlineKeyboardButton(text='📸 Отправить скриншот', callback_data='send_screenshot')
            ]
        ])
        
        # Отправляем новое сообщение
        await message.answer(rating_text, reply_markup=keyboard)
        
        # Переходим к ожиданию номера телефона
        await state.set_state(ReviewStates.waiting_phone)
        await message.answer("📱 Для получения бонуса укажите номер телефона, на котором установлено приложение Langame:")
        
    else:
        # Негативный отзыв (1-3 балла)
        negative_text = f"😔 {user.first_name}, нам жаль, что есть недочеты. Расскажите, что вам не понравилось и, как мы можем сделать нашу работу лучше!\n\nВаш комментарий будет направлен руководителю клуба. Мы постараемся исправить ситуацию.\n\nНапишите ваш отзыв 👇🏻"
        
        await message.answer(negative_text)
        await state.set_state(ReviewStates.waiting_comment)

# Начало поддержки
async def start_support(message: types.Message, user: types.User, state: FSMContext):
    logger.info(f"Начинаем диалог с администратором для пользователя {user.id}")
    
    await state.set_state(SupportStates.active)
    
    # Отправляем новое сообщение
    await message.answer(
        "Вы начали диалог с администратором. Напишите ваш вопрос 👆\n\n💡 Для завершения диалога напишите: меню, стоп, или /start",
        reply_markup=InlineKeyboardMarkup(inline_keyboard=[
            [
                InlineKeyboardButton(text='🔒 Завершить диалог', callback_data='end_support')
            ]
        ])
    )



# Показать правила
async def show_rules(message: types.Message):
    rules_text = """Добро пожаловать в клуб True Gamers!

Мы хотим, чтобы каждый гость нашего клуба получил удовольствие от игры в комфортной атмосфере. Поэтому просим соблюдать базовые правила клуба:

🧥 Верхнюю одежду оставьте в шкафу или на вешалке в BOOTCAMP. Не вешайте верхнюю одежду на спинку кресла и не оставляйте на подоконнике.

⚡ Зарядка устройств — для вашего удобства в конце каждого ряда есть розетки под подоконником, а также PowerBank от БЕРИ ЗАРЯД (1-й час бесплатно) у входа! Воздержитесь от прикасаний к компьютерным блокам на рамах.

🚻 Туалет — расположен за железной дверью, слева от шкафов, за дверью пожалуйста следуйте по указателям.

🚭 Курение — в клубе запрещены сигареты, снюс и насвай, электронные сигареты и вейпы. Исключение — электронные курилки без содержания никотина и без обильного дыма, если рядом нет детей.

🍔 Еда и напитки — вы можете заказать в нашем баре еду и напитки. Проносить свою еду и напитки — запрещено.

🤐 Старайтесь не кричать громко и не употреблять нецензурные слова, чтобы не мешать другим посетителям.

🎁 Примите участие в розыгрышах!

🏆 Ten Seconds Challenge — испытание на реакцию, которое может умножить ваше пополнение до 10 раз!

🎰 Колесо Фортуны — бессрочная и беспроигрышная лотерея, в которой можете выиграть ценные призы, к примеру девайсы, напитки или кэшбэк."""

    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text='⬅️ Вернуться в Меню', callback_data='back_to_menu')
        ]
    ])
    
    # Отправляем новое сообщение
    await message.answer(rules_text, reply_markup=keyboard)

# Обработчик текстовых сообщений
@dp.message(F.text)
async def handle_text(message: types.Message, state: FSMContext):
    user_id = message.from_user.id
    text = message.text
    
    logger.info(f"Получено текстовое сообщение от {user_id}: {text}")
    
    # Проверяем состояние поддержки
    current_state = await state.get_state()
    if current_state == SupportStates.active:
        await handle_support_message(message, user_id, text, state)
        return
    
    # Проверяем состояние бронирования
    if current_state == BookingStates.waiting_time_duration:
        await handle_time_duration(message, user_id, text, state)
        return
    
    if current_state == BookingStates.waiting_computers:
        await handle_computers(message, user_id, text, state)
        return
    
    if current_state == BookingStates.waiting_phone:
        await handle_phone(message, user_id, text, state)
        return
    
    # Проверяем состояние отзыва
    if current_state == ReviewStates.waiting_comment:
        await handle_review_comment(message, user_id, text, state)
        return
    
    if current_state == ReviewStates.waiting_phone:
        await handle_review_phone(message, user_id, text, state)
        return
    
    if current_state == ReviewStates.waiting_screenshot:
        await handle_screenshot(message, user_id, text, state)
        return
    
    if current_state == ReviewStates.waiting_feedback_phone:
        await handle_feedback_phone(message, user_id, text, state)
        return
    
    # Обработка кодов одобрения/отклонения отзывов (для админов) - УБРАНО, теперь используются кнопки
    
    # Убрано: обработка ответа администратора (теперь через reply)
    
    # Обычное сообщение
    await message.answer("Используйте /start для начала работы с ботом.")

# Обработка времени и продолжительности
async def handle_time_duration(message: types.Message, user_id: int, text: str, state: FSMContext):
    logger.info(f"Обрабатываем время и продолжительность: {text}")
    
    # Простой парсинг времени
    time_pattern = r'(\d{1,2}):(\d{2})\s+на\s+(\d+)\s+час(?:а|ов)?'
    match = re.search(time_pattern, text)
    
    if not match:
        error_text = """❌ Неверный формат времени.

Пожалуйста, используйте один из форматов:
• "с 14:00 на 3 часа"
• "14:00 на 3 часа"
• "4:00 на 3 часа"

Примеры:
• "с 15:30 на 2 часа"
• "20:00 на 4 часа" """
        
        await message.answer(error_text)
        return
    
    hours, minutes, duration = match.groups()
    time_str = f"{int(hours):02d}:{int(minutes):02d}"
    
    await state.update_data(time=time_str, duration=int(duration))
    await state.set_state(BookingStates.waiting_computers)
    
    await message.answer("Сколько мест хотите забронировать?")

# Обработка количества компьютеров
async def handle_computers(message: types.Message, user_id: int, text: str, state: FSMContext):
    try:
        computers = int(text)
        if computers < 1 or computers > 10:
            await message.answer("❌ Пожалуйста, введите число от 1 до 10")
            return
    except ValueError:
        await message.answer("❌ Пожалуйста, введите число от 1 до 10")
        return
    
    await state.update_data(computers=computers)
    await state.set_state(BookingStates.waiting_zone)
    
    # Создаем клавиатуру для выбора зоны
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text='PS5', callback_data='zone:ps5')],
        [InlineKeyboardButton(text='NORMAL', callback_data='zone:normal')],
        [InlineKeyboardButton(text='VIP', callback_data='zone:vip')],
        [
            InlineKeyboardButton(text='BOOTCAMP TRIO', callback_data='zone:bootcamp_trio'),
            InlineKeyboardButton(text='BOOTCAMP DUO', callback_data='zone:bootcamp_duo')
        ]
    ])
    
    await message.answer("Выберите зону для игры", reply_markup=keyboard)

# Обработка телефона
async def handle_phone(message: types.Message, user_id: int, text: str, state: FSMContext):
    # Простая валидация телефона
    phone_pattern = r'^(\+7|7|8)?\s?\(?(\d{3})\)?\s?(\d{3})-?(\d{2})-?(\d{2})$'
    if not re.search(phone_pattern, text.replace(' ', '')):
        await message.answer("❌ Неверный формат номера телефона. Используйте формат: +7 (900) 123-45-67")
        return
    
    await state.update_data(phone=text)
    
    # Получаем все данные бронирования
    data = await state.get_data()
    
    # Отправляем заявку в группу администраторов
    await send_booking_request(message, user_id, data)
    
    # Добавляем бронирование в статистику
    add_booking_to_statistics()
    
    # Очищаем состояние
    await state.clear()
    
    await message.answer("✅ Ваша заявка на бронирование отправлена! Администратор свяжется с вами в ближайшее время.")

# Отправка заявки на бронирование
async def send_booking_request(message: types.Message, user_id: int, data: dict):
    zone_name = next((zone['name'] for zone in ZONES if zone['id'] == data.get('zone')), data.get('zone', 'Неизвестно'))
    
    booking_text = f"""🔔 Заявка на бронирование

📅 Дата: {data.get('date')}
🕐 Время: {data.get('time')}
💻 Количество компов: {data.get('computers')}
🎮 Зона: {zone_name}

📞 Телефон: {data.get('phone')}
👤 Telegram: {message.from_user.first_name} {message.from_user.last_name or ''} @{message.from_user.username or 'без username'}"""

    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text='✅ Одобрить', callback_data=f'approve_booking:{user_id}'),
            InlineKeyboardButton(text='❌ Отклонить', callback_data=f'reject_booking:{user_id}')
        ]
    ])
    
    try:
        # Пытаемся отправить в топик, если не получается - отправляем без топика
        try:
            await bot.send_message(
                SUPPORT_GROUP_ID,
                booking_text,
                reply_markup=keyboard,
                message_thread_id=BOOKING_TOPIC_ID
            )
        except Exception as topic_error:
            logger.warning(f"Не удалось отправить в топик {BOOKING_TOPIC_ID}, отправляем без топика: {topic_error}")
            await bot.send_message(
                SUPPORT_GROUP_ID,
                booking_text,
                reply_markup=keyboard
            )
        
        logger.info(f"Заявка на бронирование отправлена в группу для пользователя {user_id}")
    except Exception as e:
        logger.error(f"Ошибка отправки заявки: {e}")

# Обработка сообщений поддержки
async def handle_support_message(message: types.Message, user_id: int, text: str, state: FSMContext):
    if text.lower() in ['закончить', 'стоп', 'конец', 'end', '/start', 'меню']:
        await state.clear()
        await message.answer("🔒 Вы завершили диалог с администратором. Возвращайтесь в главное меню!", 
                           reply_markup=get_main_menu())
        return
    
    # Пересылаем сообщение в группу поддержки
    support_text = f"""💬 Сообщение от пользователя

👤 {message.from_user.first_name} {message.from_user.last_name or ''} @{message.from_user.username or 'без username'} #ID{user_id}

📝 {text}"""

    # Убираем кнопку ответа - теперь используется reply

    try:
        # Пытаемся отправить в топик, если не получается - отправляем без топика
        try:
            await bot.send_message(
                SUPPORT_GROUP_ID,
                support_text,
                message_thread_id=MESSAGES_TOPIC_ID
            )
        except Exception as topic_error:
            logger.warning(f"Не удалось отправить в топик {MESSAGES_TOPIC_ID}, отправляем без топика: {topic_error}")
            await bot.send_message(
                SUPPORT_GROUP_ID,
                support_text
            )
        
        await message.answer("✅ Ваше сообщение отправлено администратору. Ожидайте ответа.")
    except Exception as e:
        logger.error(f"Ошибка отправки сообщения поддержки: {e}")
        await message.answer("❌ Произошла ошибка при отправке сообщения. Попробуйте позже.")

# Обработка комментария для негативного отзыва
async def handle_review_comment(message: types.Message, user_id: int, text: str, state: FSMContext):
    # Сохраняем комментарий
    await state.update_data(comment=text)
    await state.set_state(ReviewStates.waiting_feedback_phone)
    
    await message.answer("Напишите номер телефона, чтобы нам было проще проанализировать ситуацию и вернуться к вам с обратной связью.")

# Обработка номера телефона для обратной связи
async def handle_feedback_phone(message: types.Message, user_id: int, text: str, state: FSMContext):
    # Простая валидация телефона
    phone_pattern = r'^(\+7|7|8)?\s?\(?(\d{3})\)?\s?(\d{3})-?(\d{2})-?(\d{2})$'
    if not re.search(phone_pattern, text.replace(' ', '')):
        await message.answer("❌ Неверный формат номера телефона. Используйте формат: +7 (900) 123-45-67")
        return
    
    # Сохраняем номер телефона и отправляем отзыв в группу
    await state.update_data(phone=text)
    
    # Отправляем негативный отзыв в группу
    await send_negative_review(message, user_id, state)
    
    # Очищаем состояние
    await state.clear()
    
    await message.answer("✅ Ваш отзыв отправлен руководителю клуба. Мы постараемся исправить ситуацию и свяжемся с вами.")

# Обработка номера телефона для отзыва
async def handle_review_phone(message: types.Message, user_id: int, text: str, state: FSMContext):
    # Простая валидация телефона
    phone_pattern = r'^(\+7|7|8)?\s?\(?(\d{3})\)?\s?(\d{3})-?(\d{2})-?(\d{2})$'
    if not re.search(phone_pattern, text.replace(' ', '')):
        await message.answer("❌ Неверный формат номера телефона. Используйте формат: +7 (900) 123-45-67")
        return
    
    # Сохраняем номер телефона
    await state.update_data(phone=text)
    await state.set_state(ReviewStates.waiting_screenshot)
    
    await message.answer("📸 Теперь отправьте скриншот вашего отзыва:")

# Обработка скриншота
async def handle_screenshot(message: types.Message, user_id: int, text: str, state: FSMContext):
    await message.answer("📸 Пожалуйста, отправьте скриншот вашего отзыва.")

# Обработчик фотографий
@dp.message(F.photo)
async def handle_photo(message: types.Message, state: FSMContext):
    current_state = await state.get_state()
    
    # Проверяем, отправлена ли фотография в топик контроля порядка
    if (hasattr(message, 'message_thread_id') and 
        message.message_thread_id == CONTROL_TOPIC_ID and
        message.chat.id == int(SUPPORT_GROUP_ID)):
        # Добавляем фотографию в счетчик контроля порядка
        add_control_photo()
        logger.info(f"Получена фотография контроля порядка. Всего сегодня: {get_control_photos_count()}")
        return
    
    if current_state == ReviewStates.waiting_screenshot:
        await handle_review_screenshot(message, state)
    else:
        await message.answer("📸 Фотографии принимаются только для скриншотов отзывов.")

# Отправка негативного отзыва в группу
async def send_negative_review(message: types.Message, user_id: int, state: FSMContext):
    data = await state.get_data()
    rating = data.get('rating', 'Не указано')
    comment = data.get('comment', 'Не указан')
    phone = data.get('phone', 'Не указан')
    
    negative_review_text = f"""😔 Негативный отзыв

📊 Поставил балл: {rating}
📝 Комментарий: {comment}
📱 Телефон: {phone}
👤 Telegram: {message.from_user.first_name} {message.from_user.last_name or ''} @{message.from_user.username or 'без username'}

⚠️ Требует внимания руководителя клуба"""

    try:
        # Пытаемся отправить в топик, если не получается - отправляем без топика
        try:
            await bot.send_message(
                SUPPORT_GROUP_ID,
                negative_review_text,
                message_thread_id=REVIEWS_TOPIC_ID
            )
        except Exception as topic_error:
            logger.warning(f"Не удалось отправить в топик {REVIEWS_TOPIC_ID}, отправляем без топика: {topic_error}")
            await bot.send_message(
                SUPPORT_GROUP_ID,
                negative_review_text
            )
        
        logger.info(f"Негативный отзыв отправлен в группу для пользователя {user_id}")
    except Exception as e:
        logger.error(f"Ошибка отправки негативного отзыва: {e}")

# Обработка скриншота отзыва
async def handle_review_screenshot(message: types.Message, state: FSMContext):
    data = await state.get_data()
    rating = data.get('rating', 'Не указано')
    phone = data.get('phone', 'Не указан')
    
    review_text = f"""⭐ Позитивный отзыв

📊 Поставил балл: {rating}
📱 Номер Langame: {phone}
👤 Telegram: {message.from_user.first_name} {message.from_user.last_name or ''} @{message.from_user.username or 'без username'}"""

    # Создаем кнопки для одобрения/отклонения
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text='✅ Одобрить', callback_data=f'approve_review:{message.from_user.id}'),
            InlineKeyboardButton(text='❌ Отклонить', callback_data=f'reject_review:{message.from_user.id}')
        ]
    ])

    try:
        # Пытаемся отправить в топик, если не получается - отправляем без топика
        try:
            await bot.send_photo(
                SUPPORT_GROUP_ID,
                message.photo[-1].file_id,
                caption=review_text,
                reply_markup=keyboard,
                message_thread_id=REVIEWS_TOPIC_ID
            )
        except Exception as topic_error:
            logger.warning(f"Не удалось отправить в топик {REVIEWS_TOPIC_ID}, отправляем без топика: {topic_error}")
            await bot.send_photo(
                SUPPORT_GROUP_ID,
                message.photo[-1].file_id,
                caption=review_text,
                reply_markup=keyboard
            )
        
        # Добавляем отправку скриншота в статистику
        add_screenshot_to_statistics()
        
        await message.answer("✅ Ваш отзыв отправлен! Администратор рассмотрит его в ближайшее время.")
        await state.clear()
        
    except Exception as e:
        logger.error(f"Ошибка отправки отзыва: {e}")
        await message.answer("❌ Произошла ошибка при отправке отзыва. Попробуйте позже.")

# Обработка одобрения бронирования
async def approve_booking(message: types.Message, user_id: int):
    try:
        # Отправляем уведомление пользователю
        await bot.send_message(
            user_id,
            "✅ Ваша заявка на бронирование одобрена! Администратор свяжется с вами для подтверждения деталей."
        )
        
        # Обновляем сообщение в группе
        await message.edit_reply_markup(
            reply_markup=InlineKeyboardMarkup(inline_keyboard=[
                [InlineKeyboardButton(text='✅ Одобрено', callback_data='already_approved')]
            ])
        )
        
        await message.answer("✅ Бронирование одобрено! Пользователь уведомлен.")
        
    except Exception as e:
        logger.error(f"Ошибка при одобрении бронирования: {e}")
        await message.answer("❌ Произошла ошибка при одобрении бронирования.")

# Обработка отклонения бронирования
async def reject_booking(message: types.Message, user_id: int):
    try:
        # Отправляем уведомление пользователю
        await bot.send_message(
            user_id,
            "❌ К сожалению, ваша заявка на бронирование отклонена. Пожалуйста, свяжитесь с администратором для уточнения деталей."
        )
        
        # Обновляем сообщение в группе
        await message.edit_reply_markup(
            reply_markup=InlineKeyboardMarkup(inline_keyboard=[
                [InlineKeyboardButton(text='❌ Отклонено', callback_data='already_rejected')]
            ])
        )
        
        await message.answer("❌ Бронирование отклонено! Пользователь уведомлен.")
        
    except Exception as e:
        logger.error(f"Ошибка при отклонении бронирования: {e}")
        await message.answer("❌ Произошла ошибка при отклонении бронирования.")

# Обработка одобрения отзыва
async def approve_review(message: types.Message, user_id: int):
    try:
        # Отправляем уведомление пользователю
        await bot.send_message(
            user_id,
            "🎉 Ваш отзыв одобрен! Спасибо за обратную связь.\n\n💰 Бонус будет начислен на ваш счет в ближайшее время."
        )
        
        # Обновляем сообщение в группе
        await message.edit_reply_markup(
            reply_markup=InlineKeyboardMarkup(inline_keyboard=[
                [InlineKeyboardButton(text='✅ Одобрено', callback_data='already_approved')]
            ])
        )
        
        await message.answer("✅ Отзыв одобрен! Пользователь получил сообщение о подтверждении отзыва.")
        
    except Exception as e:
        logger.error(f"Ошибка при одобрении отзыва: {e}")
        await message.answer("❌ Произошла ошибка при одобрении отзыва.")

# Обработка отклонения отзыва
async def reject_review(message: types.Message, user_id: int):
    try:
        # Отправляем уведомление пользователю
        await bot.send_message(
            user_id,
            "😔 К сожалению, администратор не принял ваш отзыв/скриншот.\nСвяжитесь с администратором, чтобы выяснить подробности."
        )
        
        # Обновляем сообщение в группе
        await message.edit_reply_markup(
            reply_markup=InlineKeyboardMarkup(inline_keyboard=[
                [InlineKeyboardButton(text='❌ Отклонено', callback_data='already_rejected')]
            ])
        )
        
        await message.answer("❌ Отзыв отклонен! Пользователь уведомлен.")
        
    except Exception as e:
        logger.error(f"Ошибка при отклонении отзыва: {e}")
        await message.answer("❌ Произошла ошибка при отклонении отзыва.")

# Функции для ответов админа удалены - теперь используется reply

# Функции контроля порядка
def reset_daily_control_photos():
    """Сбрасывает счетчик фотографий контроля на новый день"""
    global control_photos_today
    today = datetime.now().date()
    if control_photos_today['date'] != today:
        control_photos_today['count'] = 0
        control_photos_today['date'] = today
        logger.info("Счетчик фотографий контроля порядка сброшен на новый день")

def add_control_photo():
    """Добавляет фотографию в счетчик контроля порядка"""
    global control_photos_today
    reset_daily_control_photos()
    control_photos_today['count'] += 1
    logger.info(f"Добавлена фотография контроля порядка. Всего сегодня: {control_photos_today['count']}")

def get_control_photos_count() -> int:
    """Возвращает количество фотографий контроля за сегодня"""
    reset_daily_control_photos()
    return control_photos_today['count']

async def count_photos_in_topic(topic_id: int, start_time: datetime, end_time: datetime) -> int:
    """Подсчитывает количество фотографий в топике за определенный период"""
    try:
        # Используем наш локальный счетчик фотографий
        return get_control_photos_count()
        
    except Exception as e:
        logger.error(f"Ошибка при подсчете фотографий: {e}")
        return 0

async def check_control_order():
    """Проверяет контроль порядка - должно быть 6 фотографий за день"""
    try:
        # Получаем текущую дату в часовом поясе Оренбурга
        orenburg_tz = pytz.timezone('Asia/Yekaterinburg')
        now_orenburg = datetime.now(orenburg_tz)
        
        # Начало дня (00:00)
        start_of_day = now_orenburg.replace(hour=0, minute=0, second=0, microsecond=0)
        
        # Конец дня (23:59)
        end_of_day = now_orenburg.replace(hour=23, minute=59, second=59, microsecond=999999)
        
        # Подсчитываем фотографии в топике контроля за сегодня
        photo_count = await count_photos_in_topic(CONTROL_TOPIC_ID, start_of_day, end_of_day)
        
        logger.info(f"Найдено {photo_count} фотографий в топике контроля за сегодня")
        
        if photo_count >= 6:
            # Контроль порядка пройден
            control_message = "✅ Контроль порядка: Пройден"
            
            # Отправляем сообщение с зеленой галочкой
            sent_message = await bot.send_message(
                SUPPORT_GROUP_ID,
                control_message,
                message_thread_id=CONTROL_TOPIC_ID
            )
            
            # Добавляем реакцию к сообщению
            try:
                await bot.set_message_reaction(
                    chat_id=SUPPORT_GROUP_ID,
                    message_id=sent_message.message_id,
                    reaction=[types.ReactionTypeEmoji(emoji="✅")]
                )
            except Exception as reaction_error:
                logger.warning(f"Не удалось добавить реакцию: {reaction_error}")
            
            logger.info("Контроль порядка пройден - отправлено подтверждение")
            
        else:
            # Контроль порядка не пройден
            missing_photos = 6 - photo_count
            control_message = f"❌ Контроль порядка не пройден: Идет уборка\n\nЗагружено {photo_count} из 6 фотографий.\nНеобходимо еще {missing_photos} фото для прохождения контроля порядка."
            
            # Отправляем напоминание
            sent_message = await bot.send_message(
                SUPPORT_GROUP_ID,
                control_message,
                message_thread_id=CONTROL_TOPIC_ID
            )
            
            # Добавляем реакцию к сообщению
            try:
                await bot.set_message_reaction(
                    chat_id=SUPPORT_GROUP_ID,
                    message_id=sent_message.message_id,
                    reaction=[types.ReactionTypeEmoji(emoji="❌")]
                )
            except Exception as reaction_error:
                logger.warning(f"Не удалось добавить реакцию: {reaction_error}")
            
            logger.info(f"Контроль порядка не пройден - отправлено напоминание (фото: {photo_count}/6)")
        
    except Exception as e:
        logger.error(f"Ошибка при проверке контроля порядка: {e}")

async def schedule_control_checks():
    """Планировщик проверок контроля порядка в обед (13:00) и ночью (23:00)"""
    orenburg_tz = pytz.timezone('Asia/Yekaterinburg')
    
    while True:
        try:
            # Получаем текущее время в Оренбурге
            now_orenburg = datetime.now(orenburg_tz)
            
            # Время проверок: 13:00 (обед) и 23:00 (ночь)
            lunch_check = now_orenburg.replace(hour=13, minute=0, second=0, microsecond=0)
            night_check = now_orenburg.replace(hour=23, minute=0, second=0, microsecond=0)
            
            # Определяем следующую проверку
            next_check = None
            check_type = ""
            
            if now_orenburg < lunch_check:
                # До обеденной проверки
                next_check = lunch_check
                check_type = "обеденная"
            elif now_orenburg < night_check:
                # До ночной проверки
                next_check = night_check
                check_type = "ночная"
            else:
                # После ночной проверки - следующая обеденная завтра
                next_check = lunch_check + timedelta(days=1)
                check_type = "обеденная"
            
            # Вычисляем время ожидания в секундах
            sleep_seconds = (next_check - now_orenburg).total_seconds()
            
            logger.info(f"Следующая {check_type} проверка контроля порядка: {next_check.strftime('%Y-%m-%d %H:%M:%S')} (через {sleep_seconds/3600:.1f} часов)")
            
            # Ждем до времени проверки
            await asyncio.sleep(sleep_seconds)
            
            # Выполняем проверку контроля порядка
            await check_control_order()
            
        except Exception as e:
            logger.error(f"Ошибка в планировщике контроля порядка: {e}")
            # В случае ошибки ждем час и пробуем снова
            await asyncio.sleep(3600)

# Планировщик для ежедневного отчета
async def schedule_daily_report():
    """Планировщик для отправки ежедневного отчета в 23:58 по оренбургскому времени"""
    orenburg_tz = pytz.timezone('Asia/Yekaterinburg')  # Оренбург в часовом поясе UTC+5
    
    while True:
        try:
            # Получаем текущее время в Оренбурге
            now_orenburg = datetime.now(orenburg_tz)
            
            # Вычисляем время следующего отчета (23:58)
            next_report = now_orenburg.replace(hour=23, minute=58, second=0, microsecond=0)
            
            # Если время уже прошло сегодня, переносим на завтра
            if now_orenburg >= next_report:
                next_report += timedelta(days=1)
            
            # Вычисляем время ожидания в секундах
            sleep_seconds = (next_report - now_orenburg).total_seconds()
            
            logger.info(f"Следующий отчет будет отправлен: {next_report.strftime('%Y-%m-%d %H:%M:%S')} (через {sleep_seconds/3600:.1f} часов)")
            
            # Ждем до времени отправки
            await asyncio.sleep(sleep_seconds)
            
            # Отправляем отчет
            await send_daily_report()
            
        except Exception as e:
            logger.error(f"Ошибка в планировщике отчетов: {e}")
            # В случае ошибки ждем час и пробуем снова
            await asyncio.sleep(3600)

# Настройка команд бота
async def setup_bot_commands():
    """Настраивает постоянные команды бота"""
    commands = [
        BotCommand(command="start", description="🏠 Главное меню"),
        BotCommand(command="menu", description="📋 Быстрый доступ к меню"),
        BotCommand(command="help", description="❓ Справка по боту")
    ]
    
    try:
        await bot.set_my_commands(commands)
        logger.info("✅ Bot commands set successfully")
    except Exception as e:
        logger.error(f"❌ Error setting bot commands: {e}")

# Главная функция
async def main():
    logger.info("🤖 Starting True Gamers Bot...")
    
    # Получаем информацию о боте
    bot_info = await bot.get_me()
    logger.info(f"📱 Bot username: @{bot_info.username}")
    
    # Настраиваем команды бота
    await setup_bot_commands()
    
    logger.info("✅ Bot is ready to receive messages!")
    logger.info(f"📋 Support group ID: {SUPPORT_GROUP_ID}")
    logger.info(f"👥 Admin IDs: {ADMIN_IDS}")
    
    # Запускаем планировщик отчетов в фоне
    asyncio.create_task(schedule_daily_report())
    logger.info("📊 Daily report scheduler started")
    
    # Запускаем планировщик контроля порядка в фоне
    asyncio.create_task(schedule_control_checks())
    logger.info("🧹 Control order scheduler started")
    
    # Запускаем бота
    await dp.start_polling(bot)

if __name__ == '__main__':
    asyncio.run(main())
