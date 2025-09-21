#!/usr/bin/env python
# -*- coding: utf-8 -*-

import time
import threading
import requests
import json
import os
import random

# إعدادات API
TWELVE_DATA_API_KEY = os.environ.get("TWELVE_DATA_API_KEY", "257304b9743e4c1eb6c3c0a6e55dbf6d")
TELEGRAM_BOT_TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN", "8243641621:AAEEhTwkcErNDJQXwtL5lSz5nX7YgnIEQo8")
CHAT_ID = os.environ.get("CHAT_ID", "1602450100")

# أزواج العملات للمراقبة
WATCHED_PAIRS = [
    ("EUR", "USD"),
    ("USD", "JPY"),
    ("AUD", "USD"),
]

# دالة لإرسال رسالة عبر Telegram
def send_telegram(message):
    try:
        url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
        data = {
            "chat_id": CHAT_ID,
            "text": message
        }
        response = requests.post(url, data=data)
        if response.status_code == 200:
            print(f"تم إرسال الرسالة: {message}")
        else:
            print(f"خطأ في إرسال الرسالة: {response.status_code}")
    except Exception as e:
        print(f"خطأ في إرسال رسالة Telegram: {e}")

# دالة لجلب البيانات من Twelve Data
def get_forex_data(from_symbol, to_symbol):
    try:
        url = f"https://api.twelvedata.com/price"
        params = {
            "symbol": f"{from_symbol}/{to_symbol}",
            "apikey": TWELVE_DATA_API_KEY
        }
        response = requests.get(url, params=params)
        if response.status_code == 200:
            data = response.json()
            if "price" in data:
                return float(data["price"])
        return None
    except Exception as e:
        print(f"Error fetching data from Twelve Data: {e}")
        return None

# دالة لتحليل الإشارات باستخدام منطق يدوي أكثر تعقيدًا
def analyze_simple_signal(current_price, price_history_list):
    if len(price_history_list) < 5: # نحتاج لعدد أكبر من الأسعار لتحليل أفضل
        return "HOLD", 0.0

    # حساب المتوسط المتحرك البسيط (SMA) لآخر 5 أسعار
    sma_5 = sum(price_history_list[-5:]) / 5

    # حساب المتوسط المتحرك البسيط (SMA) لآخر 10 أسعار
    if len(price_history_list) >= 10:
        sma_10 = sum(price_history_list[-10:]) / 10
    else:
        sma_10 = sma_5 # استخدام نفس القيمة إذا لم تتوفر 10 أسعار

    signal = "HOLD"
    confidence = 0.0

    # استراتيجية بسيطة: تقاطع المتوسطات المتحركة
    if sma_5 > sma_10 and current_price > sma_5: # اتجاه صاعد
        signal = "CALL"
        confidence = 0.8
    elif sma_5 < sma_10 and current_price < sma_5: # اتجاه هابط
        signal = "PUT"
        confidence = 0.8

    # إضافة منطق لتجنب الإشارات المتكررة بسرعة
    # (يمكن تحسين هذا المنطق ليكون أكثر تعقيدًا)
    if len(price_history_list) > 1 and signal != "HOLD":
        last_signal_price = price_history_list[-2]
        if (signal == "CALL" and current_price < last_signal_price) or \
           (signal == "PUT" and current_price > last_signal_price):
            signal = "HOLD" # إلغاء الإشارة إذا كانت عكس الاتجاه الأخير
            confidence = 0.0

    return signal, confidence

# متغير للتحكم في تشغيل البوت
bot_running = False
price_history = {pair: [] for pair in WATCHED_PAIRS}
bot_thread = None

# دالة لتشغيل البوت
def run_bot():
    global bot_running, price_history
    send_telegram("🤖 تم تشغيل بوت إشارات الفوركس لـ Pocket Option")
    
    while bot_running:
        for from_symbol, to_symbol in WATCHED_PAIRS:
            if not bot_running:
                break
            
            pair_key = (from_symbol, to_symbol)
            current_price = get_forex_data(from_symbol, to_symbol)
            
            if current_price is not None:
                # إضافة السعر الحالي إلى التاريخ
                price_history[pair_key].append(current_price)
                
                # الاحتفاظ بآخر 20 سعرًا فقط (للمتوسطات المتحركة)
                if len(price_history[pair_key]) > 20:
                    price_history[pair_key] = price_history[pair_key][-20:]
                
                # تحليل الإشارة
                signal, confidence = analyze_simple_signal(current_price, price_history[pair_key])
                if signal != 'HOLD':
                    message = f"📊 إشارة تداول لـ {from_symbol}/{to_symbol}: {signal}\n💰 السعر الحالي: {current_price}\n🎯 ثقة: {confidence:.2f}"
                    send_telegram(message)
                else:
                    print(f"لا توجد إشارة لـ {from_symbol}/{to_symbol} في الوقت الحالي.")
            else:
                print(f"لم يتمكن من جلب البيانات لزوج {from_symbol}/{to_symbol}")
            
            time.sleep(30)  # انتظار 30 ثانية بين كل زوج
        
        if bot_running:
            time.sleep(180)  # انتظار 3 دقائق قبل الدورة التالية

def start_bot():
    global bot_running, bot_thread
    if not bot_running:
        bot_running = True
        bot_thread = threading.Thread(target=run_bot)
        bot_thread.daemon = True
        bot_thread.start()
        return True
    return False

def stop_bot():
    global bot_running, bot_thread
    if bot_running:
        bot_running = False
        if bot_thread and bot_thread.is_alive():
            bot_thread.join(timeout=5) # انتظر حتى ينتهي الثريد
        send_telegram("⏹️ تم إيقاف بوت إشارات الفوركس")
        return True
    return False

def get_bot_status():
    global bot_running
    return bot_running


