from flask import Blueprint, jsonify, request
from src.forex_bot import start_bot, stop_bot, get_bot_status

bot_bp = Blueprint('bot', __name__)

@bot_bp.route('/start', methods=['POST'])
def start():
    """تشغيل البوت"""
    if start_bot():
        return jsonify({"status": "success", "message": "تم تشغيل البوت بنجاح"})
    else:
        return jsonify({"status": "error", "message": "البوت يعمل بالفعل"})

@bot_bp.route('/stop', methods=['POST'])
def stop():
    """إيقاف البوت"""
    if stop_bot():
        return jsonify({"status": "success", "message": "تم إيقاف البوت بنجاح"})
    else:
        return jsonify({"status": "error", "message": "البوت متوقف بالفعل"})

@bot_bp.route('/status', methods=['GET'])
def status():
    """الحصول على حالة البوت"""
    is_running = get_bot_status()
    return jsonify({
        "status": "running" if is_running else "stopped",
        "message": "البوت يعمل" if is_running else "البوت متوقف"
    })

