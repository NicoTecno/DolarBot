# Bot de Telegram - Alerta de Dólar (BNA)

¡El desarrollo del bot de cotización ha concluido exitosamente! Ahora cuentas con un script en Python que puedes correr en tu PC en segundo plano para estar siempre notificado.

## ¿Qué se implementó?

- **Scraper BNA**: Un módulo web scraper que analiza la tabla de cotizaciones directamente en el sitio del Banco Nación.
- **Cliente DolarAPI**: Un cliente HTTP complementario a la oficial para obtener la versión "DolarAPI".
- **Bot Interactivo**: Se utilizó la librería moderna `python-telegram-bot` para crear comandos interactivos que te permiten gestionar tus umbrales en vivo.
- **Sistema de Polling**: Se configuró con `apscheduler` una tarea repetitiva que evalúa la cotización en intervalos regulares (cada 15 minutos en el código) para enviarte alertas oportunas si la moneda de Venta rompe los límites que configures.

## Cómo usar el Bot ahora mismo

1. Entra a tu Telegram.
2. Abre la conversación con tu bot **@AlertaDolar2026_bot** (o búscalo en la lupa).
3. Presiona el botón `Iniciar` o escribe `/start`.
4. Visualiza los precios en vivo escribiendo `/precio`.
5. Fija una alerta de mercado escribiendo: `/alerta_alta 1400.00`
6. El bot estará chequeando precios por nosotros detrás de escena.

> [!TIP]
> **Detener/Arrancar el Bot:**
> En este momento **el bot se encuentra corriendo en el segundo plano** de esta misma sesión y yo me encargo de monitorear que esté activo. 
> Cuando cierres este proyecto o quieras correrlo manualmente desde tu terminal, solo debes situarte en `C:\Users\nico\Documents\Proyectos\AlertaCambioDolar` y ejecutar:
> ```powershell
> .\venv\Scripts\activate
> python bot.py
> ```

## Cómo alojar tu Bot gratis en Render (24/7)

Como ya subimos tu código a tu repositorio de GitHub `NicoTecno/DolarBot`, alojarlo online es súper fácil y tomará solo unos minutos:

1. Ingresa a **[Render.com](https://render.com)** y créate una cuenta usando tu mismo inicio de sesión de GitHub.
2. Haz clic en **New** (arriba a la derecha) y luego selecciona **Background Worker** (esto es crucial para que no se apague).
3. Conecta tu repositorio: En la lista te debe aparecer `DolarBot`, dale a **Connect**.
4. Configura el Worker de la siguiente manera:
   - **Name:** AlertaDolarBot (o el que quieras).
   - **Env:** `Python 3`.
   - **Build Command:** `pip install -r requirements.txt`.
   - **Start Command:** `python bot.py`.
   - **Instancia / Plan:** Free (Gratis).
5. **¡Súper Importante! Agrega tu Token**:
   - Abajo de todo hay una sección llamada **Environment Variables** (Variables de Entorno).
   - Haz clic en "Add Environment Variable".
   - **Key:** `TELEGRAM_TOKEN`
   - **Value:** Pega el mismo token larguísimo de BotFather que te di.
6. Clickea en **"Create Background Worker"**.

Verás una pantallita negra como una consola cargando, instalará el Python y en unos segundos dirá *"Bot iniciando. Presiona Ctrl+C para detener."*
A partir de ese mismo momento... ¡Ya puedes apagar tu PC! Tu bot vivirá en la nube de Render gratis, consultando precios y esperando tus mensajes.
