import asyncio
import logging
import os
import sys
from pathlib import Path
from dotenv import load_dotenv
from telethon import TelegramClient, events
from telethon.errors import FloodWaitError

import argparse

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S'
)
logger = logging.getLogger(__name__)

load_dotenv()

parser = argparse.ArgumentParser(description="Telegram Giveaway Collector")
parser.add_argument(
    '--env',
    choices=['local', 'production'],
    default='local',
    help="Environment mode (default: local)"
)
args = parser.parse_args()
ENV_MODE = args.env

logger.info(f"Running in {ENV_MODE} mode.")

DATA_DIR = Path('data')
DATA_DIR.mkdir(parents=True, exist_ok=True)

API_ID = int(os.getenv('API_ID'))
API_HASH = os.getenv('API_HASH')
TARGET_GROUP_ID = int(os.getenv('TARGET_GROUP_ID'))
SESSION_NAME = str(DATA_DIR / 'giveaway_collector')
KEYWORDS_FILE = Path('keywords.txt')


def load_keywords() -> list[str]:
    if not KEYWORDS_FILE.exists():
        logger.warning(f"File {KEYWORDS_FILE} not found. Creating empty.")
        KEYWORDS_FILE.touch()
        return []

    with open(KEYWORDS_FILE, 'r', encoding='utf-8') as f:
        keywords = [line.strip().lower() for line in f if line.strip()]

    logger.info(f"Loaded {len(keywords)} keywords.")
    return keywords


KEYWORDS = load_keywords()


def is_giveaway(text: str) -> bool:
    if not text:
        return False
    text_lower = text.lower()
    return any(keyword in text_lower for keyword in KEYWORDS)


proxy_conf = None
proxy_host = os.getenv('PROXY_HOST')
proxy_port = os.getenv('PROXY_PORT')
proxy_type = os.getenv('PROXY_TYPE', 'http')

if proxy_host and proxy_port:
    from telethon.network.connection import ConnectionTcpMTProxyRandomizedIntermediate
    from python_socks import ProxyType

    proxy_type_map = {
        'http': 'http',
        'socks5': 'socks5',
        'socks4': 'socks4'
    }

    proxy_user = os.getenv('PROXY_USER')
    proxy_pass = os.getenv('PROXY_PASS')

    proxy_dict = {
        'proxy_type': proxy_type_map.get(proxy_type.lower(), 'http'),
        'addr': proxy_host,
        'port': int(proxy_port),
        'rdns': True
    }

    if proxy_user and proxy_pass:
        proxy_dict['username'] = proxy_user
        proxy_dict['password'] = proxy_pass

    proxy_conf = proxy_dict
    logger.info(f"Using proxy: {proxy_type}://{proxy_host}:{proxy_port}")
else:
    if ENV_MODE == 'production':
        logger.error("Proxy settings are required in production mode but not provided.")
        exit(1)

    logger.info("Running without proxy")

client = TelegramClient(SESSION_NAME, API_ID, API_HASH, proxy=proxy_conf)


@client.on(events.NewMessage)
async def handler(event):
    try:
        if event.is_private or event.chat_id == TARGET_GROUP_ID:
            return

        if is_giveaway(event.raw_text):
            logger.info(
                f"Found giveaway in chat: {event.chat_id} / {event.chat.title or 'Unknown'}")

            await client.forward_messages(TARGET_GROUP_ID, event.message)
            logger.info(f"Forwarded to group {TARGET_GROUP_ID}")

            await asyncio.sleep(2)

    except FloodWaitError as e:
        logger.warning(f"Flood wait! Sleeping for {e.seconds} seconds.")
        await asyncio.sleep(e.seconds)
    except Exception as e:
        logger.error(f"Error handling message: {e}", exc_info=True)


async def main():
    logger.info("Starting giveaway collector...")

    try:
        await client.start()
        logger.info("Successfully authorized.")
        await client.run_until_disconnected()
    except KeyboardInterrupt:
        logger.info("Keyboard interrupt received. Shutting down...")
    except Exception as e:
        logger.critical(f"Fatal error: {e}", exc_info=True)
    finally:
        if client.is_connected():
            await client.disconnect()

if __name__ == '__main__':
    try:
        client.loop.run_until_complete(main())
    except KeyboardInterrupt:
        logger.info("Process stopped by user.")
        sys.exit(0)
