#!/usr/bin/env python3
"""
Bot de Telegram para controlar el pod de RunPod.
Versión para Railway.app - siempre activo.
"""
import os
import logging
import requests
from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes

# ==================== CONFIGURACIÓN ====================
# Variables de entorno (se configuran en Railway)
TELEGRAM_BOT_TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN")
AUTHORIZED_USER_IDS = []
if os.environ.get("TELEGRAM_USER_ID"):
    user_ids = os.environ.get("TELEGRAM_USER_ID").split(",")
    AUTHORIZED_USER_IDS = [int(uid.strip()) for uid in user_ids if uid.strip()]

# RunPod API
POD_ID = os.environ.get("POD_ID", "j33ph03a22ewqb")
RUNPOD_API_KEY = os.environ.get("RUNPOD_API_KEY")
RUNPOD_API_URL = "https://api.runpod.io/graphql"
CHAT_URL = f"https://{POD_ID}-80.proxy.runpod.net"

# Logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# ==================== FUNCIONES DE RUNPOD ====================

def runpod_request(query: str) -> dict:
    """Hace una petición a la API de RunPod."""
    try:
        response = requests.post(
            RUNPOD_API_URL,
            headers={
                "Content-Type": "application/json",
                "Authorization": f"Bearer {RUNPOD_API_KEY}"
            },
            json={"query": query},
            timeout=10
        )
        return response.json()
    except Exception as e:
        logger.error(f"Error en RunPod API: {e}")
        return {"errors": [{"message": str(e)}]}


def encender_pod() -> tuple[bool, str]:
    """Enciende el pod de RunPod."""
    query = f'mutation {{ podResume(input: {{ podId: "{POD_ID}" }}) {{ id desiredStatus }} }}'
    result = runpod_request(query)
    
    if "errors" in result:
        return False, f"❌ Error: {result['errors'][0]['message']}"
    
    return True, f"✅ Pod encendido exitosamente\n\n⏱️ Espera 2-3 minutos para que los servicios arranquen\n🌐 URL: {CHAT_URL}"


def apagar_pod() -> tuple[bool, str]:
    """Apaga el pod de RunPod."""
    query = f'mutation {{ podStop(input: {{ podId: "{POD_ID}" }}) {{ id desiredStatus }} }}'
    result = runpod_request(query)
    
    if "errors" in result:
        return False, f"❌ Error: {result['errors'][0]['message']}"
    
    return True, "✅ Pod apagado exitosamente\n\n💡 Los datos en /workspace están guardados"


def estado_pod() -> tuple[bool, str]:
    """Consulta el estado del pod."""
    query = f'''query {{
        pod(input: {{ podId: "{POD_ID}" }}) {{
            id
            name
            desiredStatus
            runtime {{
                uptimeInSeconds
            }}
        }}
    }}'''
    
    result = runpod_request(query)
    
    if "errors" in result:
        return False, f"❌ Error: {result['errors'][0]['message']}"
    
    pod = result["data"]["pod"]
    status = pod["desiredStatus"]
    uptime = pod["runtime"]["uptimeInSeconds"] if pod["runtime"] else 0
    
    # Formatear tiempo de actividad
    hours = uptime // 3600
    minutes = (uptime % 3600) // 60
    
    emoji = "🟢" if status == "RUNNING" else "🔴"
    
    mensaje = f"""📊 Estado del Pod

{emoji} Estado: {status}
🆔 ID: {pod['id']}
📛 Nombre: {pod['name']}
⏱️ Tiempo activo: {hours}h {minutes}m

🌐 Chat: {CHAT_URL}"""
    
    return True, mensaje


# ==================== COMANDOS DEL BOT ====================

def verificar_autorizacion(user_id: int) -> bool:
    """Verifica si el usuario está autorizado."""
    if not AUTHORIZED_USER_IDS:
        logger.warning(f"⚠️ Usuario {user_id} intentó usar el bot pero AUTHORIZED_USER_IDS está vacío")
        return True  # Permitir si no hay lista (para debugging)
    return user_id in AUTHORIZED_USER_IDS


async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Comando /start"""
    user_id = update.effective_user.id
    
    mensaje = f"""👋 ¡Hola! Soy el bot de control de RunPod

🆔 Tu User ID: `{user_id}`

Comandos disponibles:
/encender - Enciende el pod
/apagar - Apaga el pod
/estado - Consulta el estado del pod
/help - Muestra esta ayuda

🌐 Hosting: Railway.app (siempre activo)
⚡ Pod ID: {POD_ID}"""
    
    await update.message.reply_text(mensaje, parse_mode="Markdown")


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Comando /help"""
    mensaje = """📚 Ayuda del Bot

🔌 /encender - Enciende el pod
   Espera 2-3 minutos para que arranquen los servicios

🛑 /apagar - Apaga el pod
   Los datos en /workspace persisten

📊 /estado - Consulta el estado actual
   Muestra si está encendido/apagado y tiempo activo

🌐 Chat: """ + CHAT_URL
    
    await update.message.reply_text(mensaje)


async def encender_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Comando /encender"""
    user_id = update.effective_user.id
    
    if not verificar_autorizacion(user_id):
        await update.message.reply_text("❌ No estás autorizado para usar este bot")
        logger.warning(f"Usuario no autorizado: {user_id}")
        return
    
    await update.message.reply_text("🔄 Encendiendo pod...")
    
    exito, mensaje = encender_pod()
    await update.message.reply_text(mensaje)
    
    if exito:
        logger.info(f"✅ Usuario {user_id} encendió el pod")


async def apagar_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Comando /apagar"""
    user_id = update.effective_user.id
    
    if not verificar_autorizacion(user_id):
        await update.message.reply_text("❌ No estás autorizado para usar este bot")
        logger.warning(f"Usuario no autorizado: {user_id}")
        return
    
    await update.message.reply_text("🛑 Apagando pod...")
    
    exito, mensaje = apagar_pod()
    await update.message.reply_text(mensaje)
    
    if exito:
        logger.info(f"✅ Usuario {user_id} apagó el pod")


async def estado_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Comando /estado"""
    user_id = update.effective_user.id
    
    if not verificar_autorizacion(user_id):
        await update.message.reply_text("❌ No estás autorizado para usar este bot")
        logger.warning(f"Usuario no autorizado: {user_id}")
        return
    
    await update.message.reply_text("🔍 Consultando estado...")
    
    exito, mensaje = estado_pod()
    await update.message.reply_text(mensaje)


# ==================== MAIN ====================

def main():
    """Inicia el bot."""
    
    # Validar configuración
    if not TELEGRAM_BOT_TOKEN:
        logger.error("❌ TELEGRAM_BOT_TOKEN no está configurado")
        logger.error("Configura las variables de entorno en Railway")
        return
    
    if not AUTHORIZED_USER_IDS:
        logger.warning("⚠️ AUTHORIZED_USER_IDS está vacío - cualquiera puede usar el bot")
        logger.warning("⚠️ Configura TELEGRAM_USER_ID en Railway")
    
    logger.info("🚀 Iniciando bot de Telegram para RunPod Control")
    logger.info(f"📍 Hosting: Railway.app")
    logger.info(f"🆔 Pod ID: {POD_ID}")
    logger.info(f"👥 Usuarios autorizados: {len(AUTHORIZED_USER_IDS)}")
    
    # Crear aplicación
    app = Application.builder().token(TELEGRAM_BOT_TOKEN).build()
    
    # Registrar comandos
    app.add_handler(CommandHandler("start", start_command))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(CommandHandler("encender", encender_command))
    app.add_handler(CommandHandler("apagar", apagar_command))
    app.add_handler(CommandHandler("estado", estado_command))
    
    # Iniciar bot
    logger.info("✅ Bot iniciado correctamente")
    app.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == "__main__":
    main()
