"""
飞书群管理机器人主程序
"""
import json
import os
from flask import Flask, request, jsonify
from apscheduler.schedulers.background import BackgroundScheduler
from datetime import datetime

# 导入配置
try:
    from config import config
except ImportError:
    print("请先创建 config/config.py 配置文件！")
    print("可以复制 config/config.example.py 并修改相应配置")
    exit(1)

# 导入核心模块
from core.bot import FeishuBot
from core.message_handler import MessageHandler
from storage.database import Database
from utils.helpers import verify_signature, decrypt_data

# 导入功能模块
from features.lottery import LotteryHandler
from features.vote import VoteHandler
from features.duty import DutyHandler
from features.leave import LeaveHandler
from features.birthday import BirthdayHandler

# 初始化Flask应用
app = Flask(__name__)

# 初始化数据库
db = Database(config.DATA_DIR)

# 初始化飞书机器人
bot = FeishuBot(config.APP_ID, config.APP_SECRET)

# 初始化消息处理器
message_handler = MessageHandler(bot, db)

# 初始化各功能处理器
lottery_handler = LotteryHandler(bot, db, config.LOTTERY_CONFIG)
vote_handler = VoteHandler(bot, db, config.VOTE_CONFIG)
duty_handler = DutyHandler(bot, db, config.DUTY_CONFIG)
leave_handler = LeaveHandler(bot, db, {})
birthday_handler = BirthdayHandler(bot, db, {})

# 注册命令处理器
if config.FEATURES.get('lottery'):
    message_handler.register_handler('lottery', lottery_handler)

if config.FEATURES.get('vote'):
    message_handler.register_handler('vote', vote_handler)

if config.FEATURES.get('duty'):
    message_handler.register_handler('duty', duty_handler)

if config.FEATURES.get('leave'):
    message_handler.register_handler('leave', leave_handler)

if config.FEATURES.get('birthday'):
    message_handler.register_handler('birthday', birthday_handler)


@app.route('/webhook', methods=['POST'])
def webhook():
    """接收飞书webhook事件"""
    try:
        # 获取请求数据
        data = request.json

        # 处理URL验证
        if data.get('type') == 'url_verification':
            return jsonify({
                'challenge': data.get('challenge')
            })

        # 验证签名
        timestamp = request.headers.get('X-Lark-Request-Timestamp', '')
        nonce = request.headers.get('X-Lark-Request-Nonce', '')
        signature = request.headers.get('X-Lark-Signature', '')

        encrypt = data.get('encrypt', '')

        if not verify_signature(timestamp, nonce, encrypt, signature, config.VERIFICATION_TOKEN):
            return jsonify({'error': 'Invalid signature'}), 401

        # 解密数据
        if encrypt:
            decrypted = decrypt_data(config.ENCRYPT_KEY, encrypt)
            if decrypted:
                data = json.loads(decrypted)

        # 处理事件
        event_type = data.get('header', {}).get('event_type')

        if event_type == 'im.message.receive_v1':
            # 处理消息事件
            event = data.get('event', {})
            reply = message_handler.handle_message(event)

            if reply:
                # 回复消息
                message = event.get('message', {})
                message_id = message.get('message_id')

                if message_id:
                    content = json.dumps({"text": reply})
                    bot.reply_message(message_id, content, "text")

        return jsonify({'success': True})

    except Exception as e:
        print(f"Webhook error: {e}")
        return jsonify({'error': str(e)}), 500


@app.route('/health', methods=['GET'])
def health():
    """健康检查"""
    return jsonify({
        'status': 'ok',
        'timestamp': datetime.now().isoformat()
    })


def setup_scheduler():
    """设置定时任务"""
    scheduler = BackgroundScheduler()

    # 获取所有需要定时提醒的群聊
    # 注意: 实际使用时需要维护一个群聊列表
    # 这里简化处理,可以在配置中添加群聊ID列表

    # 值日生每日提醒
    if config.FEATURES.get('duty'):
        duty_time = config.SCHEDULE_CONFIG.get('duty_reminder_time', '09:00')
        hour, minute = map(int, duty_time.split(':'))

        def duty_reminder():
            # 从配置或数据库获取群聊列表
            chat_ids = getattr(config, 'CHAT_IDS', [])
            for chat_id in chat_ids:
                duty_handler.send_daily_reminder(chat_id)

        scheduler.add_job(duty_reminder, 'cron', hour=hour, minute=minute)

    # 请假每日广播
    if config.FEATURES.get('leave'):
        leave_time = config.SCHEDULE_CONFIG.get('leave_broadcast_time', '09:30')
        hour, minute = map(int, leave_time.split(':'))

        def leave_broadcast():
            chat_ids = getattr(config, 'CHAT_IDS', [])
            for chat_id in chat_ids:
                leave_handler.send_daily_broadcast(chat_id)

        scheduler.add_job(leave_broadcast, 'cron', hour=hour, minute=minute)

    # 生日祝福
    if config.FEATURES.get('birthday'):
        birthday_time = config.SCHEDULE_CONFIG.get('birthday_greeting_time', '09:00')
        hour, minute = map(int, birthday_time.split(':'))

        def birthday_greeting():
            chat_ids = getattr(config, 'CHAT_IDS', [])
            for chat_id in chat_ids:
                birthday_handler.send_birthday_greeting(chat_id)

        scheduler.add_job(birthday_greeting, 'cron', hour=hour, minute=minute)

    scheduler.start()
    print("✅ 定时任务调度器已启动")


if __name__ == '__main__':
    print("🤖 飞书群管理机器人启动中...")
    print(f"📊 数据目录: {config.DATA_DIR}")
    print(f"🔧 已启用功能: {[k for k, v in config.FEATURES.items() if v]}")

    # 启动定时任务
    setup_scheduler()

    # 启动Flask服务
    print(f"🚀 服务器启动在 {config.HOST}:{config.PORT}")
    app.run(host=config.HOST, port=config.PORT, debug=False)
