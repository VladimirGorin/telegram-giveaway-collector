# Telegram Giveaway Collector

> This project was made for youtube video. Please support it with your like and sub. Thanks!
> https://youtbe.com -- ЗАМЕНИТЬ НА РЕАЛЬНУЮ ССЫЛКУ

## Requirements

- Python 3.11+ (recommended)
- Docker and Docker Compose (for server deployment)
- Proxy (required for production mode on the server)

## Local Development

1. Install dependencies:

   ```
   python -m venv venv
   source venv/bin/activate # Windows: venv\Scripts\activate
   pip install -r requirements.txt
   ```

2. Copy `.env.example` to `.env` and fill in your credentials.

3. Run:
   `python main.py`

> First run: the script will ask for your phone number and Telegram code. The session will be saved to data/giveaway_collector.session.

## Server Deployment (Production)

> Important: A proxy is required in production mode. Without it, the script will fail (this protects against Telegram blocking datacenter IPs).

1. Authorize once (interactively):

   ```
   mkdir -p data
   docker compose run --rm -it collector
   ```

   Enter your phone number and code. After "Successfully authorized", press Ctrl+C.

2. Run in background:

   ```
   docker compose up -d
   ```

3. Check logs:
   ```
   docker compose logs -f
   ```

## Management

- Stop: `docker compose down`
- Restart: `docker compose restart` (after editing keywords.txt)
- Rebuild: `docker compose up -d --build`

## Keywords

Edit keywords.txt (one word/phrase per line). Restart the container after changes.

## License

All rights reserved. Code provided for viewing purposes only.
