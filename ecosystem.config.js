module.exports = {
  apps: [
    // 🎮 Bot 1 - True Gamers (основной)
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
        BOT_NAME: 'True Gamers Bot 1'
      },
      log_file: '/opt/telegram-bots/logs/bot1-combined.log',
      out_file: '/opt/telegram-bots/logs/bot1-out.log',
      error_file: '/opt/telegram-bots/logs/bot1-error.log',
      log_date_format: 'YYYY-MM-DD HH:mm:ss Z'
    },

    // 🎮 Bot 2 - Второй клуб (пример)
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
        BOT_NAME: 'True Gamers Bot 2'
      },
      log_file: '/opt/telegram-bots/logs/bot2-combined.log',
      out_file: '/opt/telegram-bots/logs/bot2-out.log',
      error_file: '/opt/telegram-bots/logs/bot2-error.log',
      log_date_format: 'YYYY-MM-DD HH:mm:ss Z'
    },

    // 🎮 Bot 3 - Третий клуб (пример)
    {
      name: 'bot3',
      script: 'bot_python.py',
      cwd: '/opt/telegram-bots/bot3',
      interpreter: '/opt/telegram-bots/bot3/venv/bin/python',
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
        BOT_NAME: 'True Gamers Bot 3'
      },
      log_file: '/opt/telegram-bots/logs/bot3-combined.log',
      out_file: '/opt/telegram-bots/logs/bot3-out.log',
      error_file: '/opt/telegram-bots/logs/bot3-error.log',
      log_date_format: 'YYYY-MM-DD HH:mm:ss Z'
    },

    // 🧹 Control Bot - Бот с системой контроля порядка
    {
      name: 'control-bot',
      script: 'bot_python.py',
      cwd: '/opt/telegram-bots/control-bot',
      interpreter: '/opt/telegram-bots/control-bot/venv/bin/python',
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
        BOT_NAME: 'True Gamers Control Bot',
        BOT_FEATURE: 'order_control'
      },
      log_file: '/opt/telegram-bots/logs/control-bot-combined.log',
      out_file: '/opt/telegram-bots/logs/control-bot-out.log',
      error_file: '/opt/telegram-bots/logs/control-bot-error.log',
      log_date_format: 'YYYY-MM-DD HH:mm:ss Z'
    }

    // 🎮 Добавьте новых ботов по аналогии:
    // {
    //   name: 'bot4',
    //   script: 'bot_python.py',
    //   cwd: '/opt/telegram-bots/bot4',
    //   interpreter: '/opt/telegram-bots/bot4/venv/bin/python',
    //   instances: 1,
    //   exec_mode: 'fork',
    //   autorestart: true,
    //   watch: false,
    //   max_memory_restart: '256M',
    //   kill_timeout: 5000,
    //   wait_ready: true,
    //   listen_timeout: 10000,
    //   env: {
    //     NODE_ENV: 'production',
    //     BOT_NAME: 'True Gamers Bot 4'
    //   },
    //   log_file: '/opt/telegram-bots/logs/bot4-combined.log',
    //   out_file: '/opt/telegram-bots/logs/bot4-out.log',
    //   error_file: '/opt/telegram-bots/logs/bot4-error.log',
    //   log_date_format: 'YYYY-MM-DD HH:mm:ss Z'
    // }
  ]
};

/*
📋 КОНФИГУРАЦИЯ ДЛЯ НОВЫХ БОТОВ:

1. Скопируйте блок конфигурации выше
2. Измените следующие параметры:
   - name: 'botX' (уникальное имя)
   - cwd: '/opt/telegram-bots/botX' (путь к папке бота)
   - interpreter: '/opt/telegram-bots/botX/venv/bin/python' (путь к Python)
   - env.BOT_NAME: 'Название вашего клуба'
   - log_file, out_file, error_file: '/opt/telegram-bots/logs/botX-*.log'

3. Создайте папку для бота:
   mkdir -p /opt/telegram-bots/botX

4. Скопируйте файлы:
   cp /opt/telegram-bots/aiogrambot/bot_python.py /opt/telegram-bots/botX/
   cp /opt/telegram-bots/aiogrambot/requirements.txt /opt/telegram-bots/botX/

5. Создайте виртуальное окружение:
   cd /opt/telegram-bots/botX
   python3 -m venv venv
   source venv/bin/activate
   pip install aiogram python-dotenv

6. Создайте .env файл с настройками вашего бота

7. Запустите бота:
   pm2 start ecosystem.config.js --only botX

🚀 ИЛИ используйте скрипт:
   ./quick-add-bot.sh botX

🧹 ДЛЯ БОТА С КОНТРОЛЕМ ПОРЯДКА:
   ./quick-add-bot.sh control-bot
   
   Дополнительные настройки для control-bot:
   - CONTROL_TOPIC_ID=105 (ID топика контроля порядка)
   - Проверки в 13:00 и 23:00 по Оренбургу
   - Команды: /check_control, /control_stats
*/
