import os
import asyncio
from dotenv import load_dotenv
from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes
from scraper import obtener_cotizaciones
from flask import Flask
import threading

# Configuración del servidor Dummy para hosting gratuito
app_web = Flask(__name__)
@app_web.route('/')
def home():
    return "Bot is running!"

def run_web():
    port = int(os.environ.get("PORT", 8080))
    app_web.run(host="0.0.0.0", port=port)

# Cargar variables de entorno
load_dotenv()
TOKEN = os.getenv("TELEGRAM_TOKEN")

# Diccionario muy simple para guardar alertas en memoria: 
# chat_id -> {"compra_mayor_a": X, "compra_menor_a": Y, "venta_mayor_a": Z, "venta_menor_a": W}
user_alerts = {}

def format_precio(bna_data, api_data):
    """Formatea la salida de precio para mandar a Telegram"""
    msg = "*Cotización Dólar Oficial*\n\n"
    if bna_data:
        msg += f"🏛 *BNA (Directo):*\n  Compra: ${bna_data['compra']:.2f}\n  Venta: ${bna_data['venta']:.2f}\n\n"
    else:
        msg += "🏛 *BNA (Directo):* No disponible temporalmente\n\n"
        
    if api_data:
        msg += f"🌍 *DolarAPI:* \n  Compra: ${api_data['compra']:.2f}\n  Venta: ${api_data['venta']:.2f}\n"
    return msg

async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Maneja el comando /start"""
    bienvenida = (
        "¡Hola! Soy tu bot de Alerta de Dólar.\n"
        "Usa /precio para ver la cotización actual (BNA y DolarAPI).\n"
        "Usa /alerta_alta [valor] para avisarte cuando la venta supere ese valor.\n"
        "Usa /alerta_baja [valor] para avisarte cuando la venta caiga bajo ese valor.\n"
        "Usa /estado para ver tus alertas actuales."
    )
    await update.message.reply_text(bienvenida)

async def precio_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Maneja el comando /precio"""
    cots = obtener_cotizaciones()
    await update.message.reply_text(format_precio(cots['bna'], cots['api']), parse_mode='Markdown')

async def alerta_alta_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Configura alerta por encima de un valor (venta)"""
    chat_id = update.message.chat_id
    try:
        valor = float(context.args[0].replace(',', '.'))
        if chat_id not in user_alerts:
            user_alerts[chat_id] = {}
        user_alerts[chat_id]['venta_mayor_a'] = valor
        await update.message.reply_text(f"Alerta guardada: Te avisaré cuando la venta supere los ${valor:.2f}")
    except (IndexError, ValueError):
        await update.message.reply_text("Uso correcto: /alerta_alta 1100.50")

async def alerta_baja_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Configura alerta por debajo de un valor (venta)"""
    chat_id = update.message.chat_id
    try:
        valor = float(context.args[0].replace(',', '.'))
        if chat_id not in user_alerts:
            user_alerts[chat_id] = {}
        user_alerts[chat_id]['venta_menor_a'] = valor
        await update.message.reply_text(f"Alerta guardada: Te avisaré cuando la venta caiga debajo de ${valor:.2f}")
    except (IndexError, ValueError):
        await update.message.reply_text("Uso correcto: /alerta_baja 1000.00")

async def estado_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Muestra alertas activas"""
    chat_id = update.message.chat_id
    if chat_id not in user_alerts or not user_alerts[chat_id]:
        await update.message.reply_text("No tenés alertas configuradas.")
        return
        
    alerta = user_alerts[chat_id]
    msg = "Tus alertas activas:\n"
    if 'venta_mayor_a' in alerta:
        msg += f"- Avisar si venta > ${alerta['venta_mayor_a']:.2f}\n"
    if 'venta_menor_a' in alerta:
        msg += f"- Avisar si venta < ${alerta['venta_menor_a']:.2f}\n"
    await update.message.reply_text(msg)

async def check_prices_job(context: ContextTypes.DEFAULT_TYPE):
    """Tarea que corre cada X tiempo verificando umbrales"""
    cots = obtener_cotizaciones()
    bna = cots['bna']
    if not bna: return # Si falla el scraping, no alertamos

    venta_actual = bna['venta']
    
    for chat_id, alert in user_alerts.items():
        avisar = False
        msg = f"🔔 *ALERTA DE PRECIO*\nEl dólar BNA (venta) está a ${venta_actual:.2f}\n\n"
        
        if 'venta_mayor_a' in alert and venta_actual > alert['venta_mayor_a']:
            msg += f"Superó tu alerta de ${alert['venta_mayor_a']:.2f} 📈"
            avisar = True
            # Eliminar la alerta para que no dispare infinitamente
            del alert['venta_mayor_a'] 
            
        elif 'venta_menor_a' in alert and venta_actual < alert['venta_menor_a']:
            msg += f"Cayó debajo de tu alerta de ${alert['venta_menor_a']:.2f} 📉"
            avisar = True
            del alert['venta_menor_a']

        if avisar:
            await context.bot.send_message(chat_id=chat_id, text=msg, parse_mode='Markdown')

def main():
    if not TOKEN:
        print("Falta el TELEGRAM_TOKEN en .env")
        return
        
    # Iniciar servidor web falso en segundo plano para que Render no tire error
    t = threading.Thread(target=run_web)
    t.daemon = True
    t.start()
    
    app = Application.builder().token(TOKEN).build()
    
    # Comandos
    app.add_handler(CommandHandler("start", start_command))
    app.add_handler(CommandHandler("precio", precio_command))
    app.add_handler(CommandHandler("alerta_alta", alerta_alta_command))
    app.add_handler(CommandHandler("alerta_baja", alerta_baja_command))
    app.add_handler(CommandHandler("estado", estado_command))
    
    # Tarea repetitiva cada 15 min (900 seg)
    app.job_queue.run_repeating(check_prices_job, interval=900, first=10)
    
    print("Bot iniciando. Presiona Ctrl+C para detener.")
    app.run_polling()

if __name__ == '__main__':
    main()
