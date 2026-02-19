# ⚡ Inicio Rápido: Bot en Railway.app

## 🎯 Objetivo

Tener el bot **siempre activo** para poder encender el pod incluso cuando está apagado.

---

## 📋 Pasos (5 minutos)

### 1️⃣ Descargar archivos (desde tu ordenador)

```bash
scp -P 11409 -r root@66.92.198.154:/workspace/llm-chat/railway ./runpod-telegram-bot
cd runpod-telegram-bot
```

### 2️⃣ Crear cuenta en Railway

1. Ve a: https://railway.app/
2. **Login with GitHub**
3. ✅ Listo

### 3️⃣ Subir a GitHub

```bash
# Dentro de runpod-telegram-bot/
git init
git add .
git commit -m "Bot para RunPod"

# Crear repo en https://github.com/new (nombre: runpod-telegram-bot)
# Luego:
git remote add origin https://github.com/TU_USUARIO/runpod-telegram-bot.git
git branch -M main
git push -u origin main
```

### 4️⃣ Deploy en Railway

1. Railway → **New Project**
2. **Deploy from GitHub repo**
3. Selecciona `runpod-telegram-bot`
4. Railway empezará el deploy automáticamente

### 5️⃣ Configurar Variables

En Railway → Tu proyecto → **Variables**, agregar:

```
TELEGRAM_BOT_TOKEN = TU_TOKEN_DEL_BOT_AQUI
TELEGRAM_USER_ID = TU_USER_ID_DE_TELEGRAM
POD_ID = TU_POD_ID_DE_RUNPOD
RUNPOD_API_KEY = TU_RUNPOD_API_KEY_AQUI
```

### 6️⃣ ¡Listo! Probar

1. Railway → Deployments → Ver que esté "Active" ✅
2. Railway → View Logs → Debe decir "✅ Bot iniciado"
3. Telegram → @runpod_control_bot → `/estado`

---

## 🎮 Comandos

```
/encender  → Enciende el pod (INCLUSO SI ESTÁ APAGADO ✅)
/apagar    → Apaga el pod
/estado    → Ver estado actual
```

---

## 💰 Costo

✅ **GRATIS** - Railway da $5/mes gratis
✅ Este bot usa ~$0.50/mes
✅ Te sobran $4.50

---

## 🆘 Problemas?

Ver guía completa: `/workspace/llm-chat/RAILWAY-GUIA-COMPLETA.md`

---

**🎉 Ahora el bot funciona SIEMPRE, incluso cuando el pod está apagado.**
