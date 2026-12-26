# DolarBot

> **Bot de Telegram que consulta la cotización oficial del dólar (Banco Nación) y avisa cuando supera los umbrales que definas.**

| | |
|---|---|
| **Tipo** | Bot / script utilitario |
| **Estado** | Funcional. Alertas guardadas en memoria. |
| **Stack** | Python · python-telegram-bot (con job-queue) · requests · BeautifulSoup · Flask (servidor mínimo para hosting gratuito) · python-dotenv |

**Qué demuestra**

- Scraping + API pública con tolerancia a fallos (si BNA no responde, muestra «no disponible»).
- Servidor Flask *dummy* para sobrevivir en hosting gratuito que exige un puerto abierto.

### Arquitectura de un vistazo

```mermaid
flowchart LR
    U["Usuario en Telegram"] -->|"/precio /alerta_alta /alerta_baja /estado"| BOT["bot.py"]
    BOT --> SC["scraper.py<br/>BNA + API pública"]
    JQ["Tarea periódica"] --> SC
    SC -->|"supera umbral"| BOT
    BOT --> U
```

## Qué es

Combina un scraper del sitio del Banco Nación con una API pública de cotizaciones. El bot responde a comandos y revisa los precios cada 15 minutos para disparar alertas.

## Estructura

```
bot.py            comandos, alertas y servidor Flask de salud
scraper.py        obtención de cotizaciones (BNA + API)
walkthrough.md    notas de desarrollo
```

## Cómo correrlo

```bash
pip install -r requirements.txt
# crear .env con TELEGRAM_TOKEN (token del bot, NO lo subas a Git)
python bot.py
```

## Variables de entorno

Solo se listan los nombres; los valores van en un archivo `.env` que **nunca** se sube a Git.

- `TELEGRAM_TOKEN`
- `PORT` (opcional, por defecto 8080)

## Tests

No hay tests.

## Limitaciones conocidas

- Las alertas viven en memoria: se pierden al reiniciar.
- Depende del HTML del sitio del Banco Nación.
