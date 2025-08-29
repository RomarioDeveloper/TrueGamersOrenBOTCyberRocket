# 🎮 True Gamers Bot - Telegram Bot для клубов

[![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)](https://python.org)
[![aiogram](https://img.shields.io/badge/aiogram-3.13.1-green.svg)](https://aiogram.dev)
[![PM2](https://img.shields.io/badge/PM2-6.0+-orange.svg)](https://pm2.keymetrics.io/)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

> **Многофункциональный Telegram бот для клубов с системой бронирования, отзывов, поддержки и административных функций. Управляется через PM2 для масштабируемости.**

## 📋 Содержание

- [🚀 Возможности](#-возможности)
- [🛠️ Технологии](#️-технологии)
- [📦 Установка](#-установка)
- [⚙️ Конфигурация](#️-конфигурация)
- [🌐 Деплой на сервер](#-деплой-на-сервер)
- [🔧 Добавление новых ботов](#-добавление-новых-ботов)
- [📱 Использование](#-использование)
- [🔄 Обновление](#-обновление)
- [🐛 Устранение неполадок](#-устранение-неполадок)
- [📞 Поддержка](#-поддержка)

## 🚀 Возможности

### 🎯 Основные функции
- **📅 Система бронирования** - календарь, выбор зон, подтверждение
- **⭐ Система отзывов** - оценки, комментарии, модерация
- **💬 Поддержка клиентов** - диалог с администратором
- **🏆 Рейтинги и лиги** - система достижений
- **📋 Правила и FAQ** - информационная поддержка

### 🔐 Административные функции
- **✅ Модерация заявок** - одобрение/отклонение бронирований
- **💬 Ответы клиентам** - прямое общение через группу
- **📊 Аналитика** - логирование всех действий
- **⚙️ Гибкая настройка** - конфигурация под каждый клуб

### 🚀 Масштабируемость
- **📱 Множественные боты** - один сервер, много клубов
- **🔄 Централизованное управление** - все боты через PM2
- **📊 Мониторинг** - единая панель управления
- **🔄 Автоматические обновления** - для всех ботов одновременно

## 🛠️ Технологии

- **Python 3.8+** - основной язык программирования
- **aiogram 3.13.1** - современный фреймворк для Telegram ботов
- **PM2 6.0+** - процесс-менеджер для Node.js и Python приложений
- **FSM (Finite State Machine)** - управление состояниями диалога
- **Ubuntu Server** - операционная система сервера

## 📦 Установка

### 🔧 Локальная разработка

```bash
# 1. Клонируйте репозиторий
git clone https://github.com/your-username/true-gamers-bot.git
cd true-gamers-bot

# 2. Создайте виртуальное окружение
python3 -m venv venv
source venv/bin/activate  # Linux/Mac
# или
venv\Scripts\activate     # Windows

# 3. Установите зависимости
pip install -r requirements.txt

# 4. Создайте файл .env
cp .env.example .env
# Отредактируйте .env файл

# 5. Запустите бота
python aiogrambot/bot_python.py
```

### 📋 Зависимости

```bash
# requirements.txt
aiogram==3.13.1
python-dotenv==1.0.1
# Дополнительные зависимости при необходимости
```

## ⚙️ Конфигурация

### 🔑 Создание бота

1. **Найдите @BotFather в Telegram**
2. **Отправьте команду** `/newbot`
3. **Следуйте инструкциям** для создания бота
4. **Сохраните токен** - он понадобится для настройки

### 📝 Файл .env для каждого бота

```env
# Основные настройки
TELEGRAM_BOT_TOKEN=ваш_токен_бота_здесь
SUPPORT_GROUP_ID=-1001234567890
ADMIN_IDS=123456789,987654321

# ID топиков в группе (опционально)
BOOKING_TOPIC_ID=102
REVIEWS_TOPIC_ID=103
MESSAGES_TOPIC_ID=104

# Настройки клуба
CLUB_NAME=True Gamers
CLUB_LOCATION=Минск
CLUB_PHONE=+375 (29) 123-45-67
```

### 🎯 Настройка группы поддержки

1. **Создайте группу** в Telegram
2. **Добавьте бота** в группу как администратора
3. **Получите ID группы** - отправьте `/id` боту @userinfobot
4. **Настройте топики** (опционально):
   - Бронирования
   - Отзывы  
   - Сообщения

## 🌐 Деплой на сервер

### 🖥️ Подготовка Ubuntu сервера

```bash
# Обновление системы
sudo apt update && sudo apt upgrade -y

# Установка необходимых пакетов
sudo apt install -y python3 python3-pip python3-venv git curl

# Установка Node.js и npm для PM2
curl -fsSL https://deb.nodesource.com/setup_18.x | sudo -E bash -
sudo apt-get install -y nodejs

# Проверка версий
node --version
npm --version

# Установка PM2 глобально
sudo npm install -g pm2
```

### 📁 Развертывание проекта

```bash
# Создание директории
sudo mkdir -p /opt/telegram-bots
sudo chown $USER:$USER /opt/telegram-bots
cd /opt/telegram-bots

# Клонирование проекта
git clone https://github.com/your-username/true-gamers-bot.git .

# Создание структуры для первого бота
mkdir bot1
cd bot1

# Копирование файлов бота
cp ../aiogrambot/bot_python.py .
cp ../aiogrambot/requirements.txt .

# Настройка Python окружения
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# Создание .env файла
cp ../.env.example .env
nano .env  # Отредактируйте настройки
```

### 🚀 Настройка PM2

```bash
# Создание конфигурации PM2
cd /opt/telegram-bots
nano ecosystem.config.js
```

**Содержимое ecosystem.config.js:**
```javascript
module.exports = {
  apps: [
    {
      name: 'bot1',
      script: 'bot_python.py',
      cwd: '/opt/telegram-bots/bot1',
      interpreter: '/opt/telegram-bots/bot1/venv/bin/python',
      instances: 1,
      exec_mode: 'fork',
      autorestart: true,
      watch: false,
      max_memory_restart: '256M',
      kill_timeout: 5000,
      wait_ready: true,
      listen_timeout: 10000,
      env: {
        NODE_ENV: 'production',
        BOT_NAME: 'Bot 1'
      },
      log_file: '/opt/telegram-bots/logs/bot1-combined.log',
      out_file: '/opt/telegram-bots/logs/bot1-out.log',
      error_file: '/opt/telegram-bots/logs/bot1-error.log',
      log_date_format: 'YYYY-MM-DD HH:mm:ss Z'
    }
  ]
};
```

### 🔧 Управление сервисом

```bash
# Создание папки для логов
mkdir -p /opt/telegram-bots/logs

# Запуск бота
pm2 start ecosystem.config.js

# Проверка статуса
pm2 status

# Просмотр логов
pm2 logs bot1

# Мониторинг
pm2 monit

# Сохранение конфигурации
pm2 save

# Настройка автозапуска
pm2 startup
# Выполните команду, которую покажет PM2
pm2 save
```

### 📝 Скрипт управления

```bash
# Создание скрипта
nano /opt/telegram-bots/manage.sh
```

**Содержимое manage.sh:**
```bash
#!/bin/bash

case "$1" in
    start)
        echo "🚀 Starting all bots..."
        pm2 start ecosystem.config.js
        echo "✅ All bots started"
        ;;
        
    stop)
        echo "⏹️ Stopping all bots..."
        pm2 stop all
        echo "✅ All bots stopped"
        ;;
        
    restart)
        echo "🔄 Restarting all bots..."
        pm2 restart all
        ;;
        
    status)
        echo "📊 Bot status:"
        pm2 status
        ;;
        
    logs)
        if [ -z "$2" ]; then
            echo "📋 All bots logs (Ctrl+C to exit):"
            pm2 logs
        else
            echo "📋 Logs for bot: $2"
            pm2 logs $2
        fi
        ;;
        
    start-bot)
        if [ -z "$2" ]; then
            echo "❌ Please specify bot name: $0 start-bot <bot_name>"
            exit 1
        fi
        echo "🚀 Starting bot: $2"
        pm2 start ecosystem.config.js --only $2
        ;;
        
    stop-bot)
        if [ -z "$2" ]; then
            echo "❌ Please specify bot name: $0 stop-bot <bot_name>"
            exit 1
        fi
        echo "⏹️ Stopping bot: $2"
        pm2 stop $2
        ;;
        
    restart-bot)
        if [ -z "$2" ]; then
            echo "❌ Please specify bot name: $0 restart-bot <bot_name>"
            exit 1
        fi
        echo "🔄 Restarting bot: $2"
        pm2 restart $2
        ;;
        
    add-bot)
        if [ -z "$2" ]; then
            echo "❌ Please specify bot name: $0 add-bot <bot_name>"
            exit 1
        fi
        echo "➕ Adding new bot: $2"
        mkdir -p /opt/telegram-bots/$2
        cd /opt/telegram-bots/$2
        python3 -m venv venv
        source venv/bin/activate
        pip install aiogram python-dotenv
        echo "✅ Bot $2 created. Don't forget to:"
        echo "   1. Copy bot_python.py to /opt/telegram-bots/$2/"
        echo "   2. Create .env file"
        echo "   3. Add to ecosystem.config.js"
        echo "   4. Run: pm2 start ecosystem.config.js --only $2"
        ;;
        
    remove-bot)
        if [ -z "$2" ]; then
            echo "❌ Please specify bot name: $0 remove-bot <bot_name>"
            exit 1
        fi
        echo "🗑️ Removing bot: $2"
        pm2 stop $2
        pm2 delete $2
        echo "✅ Bot $2 removed from PM2"
        ;;
        
    update)
        echo "📦 Updating all bots..."
        pm2 stop all
        cd /opt/telegram-bots
        git pull
        pm2 start ecosystem.config.js
        echo "✅ All bots updated and restarted"
        ;;
        
    monitor)
        echo "📊 Opening PM2 monitor..."
        pm2 monit
        ;;
        
    save)
        echo "💾 Saving PM2 configuration..."
        pm2 save
        echo "✅ Configuration saved"
        ;;
        
    startup)
        echo "🔧 Setting up PM2 startup..."
        pm2 startup
        pm2 save
        echo "✅ PM2 startup configured"
        ;;
        
    *)
        echo "Usage: $0 {start|stop|restart|status|logs|monitor|save|startup}"
        echo "       $0 {start-bot|stop-bot|restart-bot|add-bot|remove-bot} <bot_name>"
        echo "       $0 update"
        echo ""
        echo "Commands:"
        echo "  start           - Start all bots"
        echo "  stop            - Stop all bots"
        echo "  restart         - Restart all bots"
        echo "  status          - Show bot status"
        echo "  logs            - Show all logs"
        echo "  logs <bot>      - Show logs for specific bot"
        echo "  start-bot <bot> - Start specific bot"
        echo "  stop-bot <bot>  - Stop specific bot"
        echo "  restart-bot <bot> - Restart specific bot"
        echo "  add-bot <bot>   - Add new bot"
        echo "  remove-bot <bot> - Remove bot"
        echo "  update          - Update all bots"
        echo "  monitor         - Open PM2 monitor"
        echo "  save            - Save PM2 configuration"
        echo "  startup         - Setup PM2 startup"
        exit 1
        ;;
esac
```

```bash
# Делаем исполняемым
chmod +x /opt/telegram-bots/manage.sh
```

## 🔧 Добавление новых ботов

### 🆕 Быстрое добавление нового бота

```bash
# 1. Создаем нового бота через @BotFather в Telegram
# 2. Получаем токен и создаем группу
# 3. На сервере выполняем:

cd /opt/telegram-bots

# Создаем папку для нового бота
./manage.sh add-bot bot2

# Копируем файлы бота
cp aiogrambot/bot_python.py bot2/
cp aiogrambot/requirements.txt bot2/

# Создаем .env файл для нового бота
nano bot2/.env
```

**Содержимое .env для bot2:**
```env
TELEGRAM_BOT_TOKEN=токен_второго_бота
SUPPORT_GROUP_ID=id_второй_группы
ADMIN_IDS=id_админа_второго_клуба
BOOKING_TOPIC_ID=102
REVIEWS_TOPIC_ID=103
MESSAGES_TOPIC_ID=104
```

### 🔄 Обновление ecosystem.config.js

```bash
# Добавляем нового бота в конфигурацию
nano ecosystem.config.js
```

**Добавляем в массив apps:**
```javascript
{
  name: 'bot2',
  script: 'bot_python.py',
  cwd: '/opt/telegram-bots/bot2',
  interpreter: '/opt/telegram-bots/bot2/venv/bin/python',
  instances: 1,
  exec_mode: 'fork',
  autorestart: true,
  watch: false,
  max_memory_restart: '256M',
  kill_timeout: 5000,
  wait_ready: true,
  listen_timeout: 10000,
  env: {
    NODE_ENV: 'production',
    BOT_NAME: 'Bot 2'
  },
  log_file: '/opt/telegram-bots/logs/bot2-combined.log',
  out_file: '/opt/telegram-bots/logs/bot2-out.log',
  error_file: '/opt/telegram-bots/logs/bot2-error.log',
  log_date_format: 'YYYY-MM-DD HH:mm:ss Z'
}
```

### 🚀 Запуск нового бота

```bash
# Запускаем только нового бота
./manage.sh start-bot bot2

# Проверяем статус
./manage.sh status

# Смотрим логи
./manage.sh logs bot2
```

### 📱 Автоматизация добавления ботов

```bash
# Создаем скрипт для быстрого добавления
nano /opt/telegram-bots/quick-add-bot.sh
```

**Содержимое quick-add-bot.sh:**
```bash
#!/bin/bash

if [ -z "$1" ]; then
    echo "❌ Usage: $0 <bot_name>"
    echo "Example: $0 bot3"
    exit 1
fi

BOT_NAME=$1
BOT_DIR="/opt/telegram-bots/$BOT_NAME"

echo "🚀 Quick adding bot: $BOT_NAME"

# Создаем структуру
mkdir -p $BOT_DIR
cd $BOT_DIR

# Создаем виртуальное окружение
python3 -m venv venv
source venv/bin/activate
pip install aiogram python-dotenv

# Копируем файлы
cp /opt/telegram-bots/aiogrambot/bot_python.py .
cp /opt/telegram-bots/aiogrambot/requirements.txt .

# Создаем .env шаблон
cat > .env << EOF
TELEGRAM_BOT_TOKEN=your_bot_token_here
SUPPORT_GROUP_ID=your_group_id_here
ADMIN_IDS=your_admin_id_here
BOOKING_TOPIC_ID=102
REVIEWS_TOPIC_ID=103
MESSAGES_TOPIC_ID=104
EOF

echo "✅ Bot $BOT_NAME created successfully!"
echo ""
echo "📋 Next steps:"
echo "1. Edit .env file: nano $BOT_DIR/.env"
echo "2. Add to ecosystem.config.js"
echo "3. Start bot: ./manage.sh start-bot $BOT_NAME"
echo ""
echo "📝 Don't forget to:"
echo "- Create bot via @BotFather"
echo "- Create support group"
echo "- Add bot to group as admin"
echo "- Get group ID via @userinfobot"
```

```bash
chmod +x /opt/telegram-bots/quick-add-bot.sh
```

## 📱 Использование

### 🎮 Команды бота

- `/start` - главное меню
- `/help` - справка (если добавлена)

### 🔐 Административные команды

- **Кнопки ✅/❌** - одобрить/отклонить отзыв
- **Кнопки ✅/❌** - одобрить/отклонить бронирование

### 💬 Система поддержки

1. **Пользователь** нажимает "Написать Администратору"
2. **Бот** пересылает сообщение в группу
3. **Администратор** нажимает "💬 Ответить"
4. **Бот** отправляет ответ пользователю

### 🚀 PM2 команды

```bash
# Основные команды
pm2 start ecosystem.config.js    # Запуск всех ботов
pm2 stop all                     # Остановка всех ботов
pm2 restart all                  # Перезапуск всех ботов
pm2 status                       # Статус всех ботов

# Управление отдельными ботами
pm2 start ecosystem.config.js --only bot1    # Запуск конкретного бота
pm2 stop bot1                                # Остановка конкретного бота
pm2 restart bot1                             # Перезапуск конкретного бота

# Логи и мониторинг
pm2 logs                       # Все логи
pm2 logs bot1                  # Логи конкретного бота
pm2 monit                      # Мониторинг

# Автозапуск
pm2 startup                    # Настройка автозапуска
pm2 save                       # Сохранение конфигурации
```

## 🔄 Обновление

### 📦 Автоматическое обновление

```bash
# Cron задача (обновление каждый день в 3:00)
crontab -e

# Добавьте строку:
0 3 * * * cd /opt/telegram-bots && ./manage.sh update
```

### 🔄 Ручное обновление

```bash
# Обновление всех ботов
./manage.sh update

# Или пошагово:
pm2 stop all
cd /opt/telegram-bots
git pull
pm2 start ecosystem.config.js
```

### 📋 Обновление зависимостей

```bash
# Для конкретного бота
cd /opt/telegram-bots/bot1
source venv/bin/activate
pip install --upgrade -r requirements.txt
pm2 restart bot1

# Для всех ботов
for bot in bot1 bot2 bot3; do
    cd /opt/telegram-bots/$bot
    source venv/bin/activate
    pip install --upgrade -r requirements.txt
    pm2 restart $bot
done
```

## 🐛 Устранение неполадок

### ❌ Частые проблемы

#### Бот не запускается
```bash
# Проверьте логи
pm2 logs bot1

# Проверьте токен
cat /opt/telegram-bots/bot1/.env | grep TELEGRAM_BOT_TOKEN

# Проверьте права доступа
ls -la /opt/telegram-bots/bot1/
```

#### Ошибки с топиками
```bash
# Отключите топики в .env
BOOKING_TOPIC_ID=
REVIEWS_TOPIC_ID=
MESSAGES_TOPIC_ID=
```

#### Проблемы с правами
```bash
# Исправьте владельца
sudo chown -R $USER:$USER /opt/telegram-bots/

# Проверьте права
chmod +x /opt/telegram-bots/manage.sh
```

#### Конфликт экземпляров
```bash
# Остановите все процессы
pm2 stop all
pm2 delete all

# Проверьте, не запущен ли бот где-то еще
ps aux | grep "bot_python.py"
pkill -f "bot_python.py"

# Запустите заново
pm2 start ecosystem.config.js
```

### 📊 Мониторинг

```bash
# Статус сервиса
./manage.sh status

# Логи в реальном времени
./manage.sh logs

# Мониторинг ресурсов
pm2 monit

# Использование ресурсов
htop
df -h
free -h
```

## 📞 Поддержка

### 🆘 Получение помощи

- **📧 Email**: support@yourcompany.com
- **💬 Telegram**: @your_support_bot
- **📖 Документация**: [docs.yourcompany.com](https://docs.yourcompany.com)
- **🐛 Issues**: [GitHub Issues](https://github.com/your-username/true-gamers-bot/issues)

### 🔧 Полезные команды

```bash
# Проверка статуса всех сервисов
pm2 status
systemctl status

# Просмотр последних ошибок
pm2 logs --lines 100 | grep ERROR

# Проверка конфигурации
python3 -m py_compile /opt/telegram-bots/bot1/bot_python.py

# Тест подключения к Telegram API
curl -s "https://api.telegram.org/bot$BOT_TOKEN/getMe"

# Проверка использования диска
du -sh /opt/telegram-bots/*

# Проверка логов
tail -f /opt/telegram-bots/logs/bot1-error.log
```

### 📚 Дополнительные ресурсы

- [aiogram Documentation](https://docs.aiogram.dev/)
- [Telegram Bot API](https://core.telegram.org/bots/api)
- [Python Documentation](https://docs.python.org/)
- [PM2 Documentation](https://pm2.keymetrics.io/docs/)
- [Ubuntu Server Guide](https://ubuntu.com/server/docs)

---

## 📄 Лицензия

Этот проект распространяется под лицензией MIT. См. файл [LICENSE](LICENSE) для получения дополнительной информации.

## 🤝 Вклад в проект

Мы приветствуем вклад в развитие проекта! Пожалуйста, ознакомьтесь с [CONTRIBUTING.md](CONTRIBUTING.md) для получения информации о том, как внести свой вклад.

---

**⭐ Если этот проект помог вам, поставьте звездочку на GitHub!**

**🔄 Последнее обновление**: 29.08.2025
**📱 Версия**: 2.0.0
**🐍 Python**: 3.8+
**🚀 PM2**: 6.0+
