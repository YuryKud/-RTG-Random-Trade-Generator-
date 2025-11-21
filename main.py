import logging
import os
from dotenv import load_dotenv
from exchange import BybitAPI
from rtg import RandomTradeGenerator

# Загружаем переменные окружения
load_dotenv()

# --- Настройки логирования ---
log_filename = "rtg.log"

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[
        logging.FileHandler(log_filename, mode="a",
                            encoding="utf-8"),  # Теперь UTF-8
        logging.StreamHandler()  # Вывод логов в консоль
    ]
)

# --- Настройки бота ---
API_KEY = os.getenv("API_KEY")
API_SECRET = os.getenv("API_SECRET")
SYMBOL = os.getenv("SYMBOL", "BTCUSDT")
TIMEFRAME = os.getenv("TIMEFRAME", 60)
RANGE_PERIOD = int(os.getenv("RANGE_PERIOD", 5))
POSITION_SIZE_PCT = float(os.getenv("POSITION_SIZE_PCT", 0.01))
PROFIT_FACTOR = float(os.getenv("PROFIT_FACTOR", 5))
REQUEST_INTERVAL = int(os.getenv("REQUEST_INTERVAL", 60))

if __name__ == "__main__":
    logging.info("Запуск RTG (Random Trade Generator)...")
    api = BybitAPI(API_KEY, API_SECRET, testnet=False)
    rtg = RandomTradeGenerator(api, SYMBOL, TIMEFRAME, RANGE_PERIOD,
                               POSITION_SIZE_PCT, PROFIT_FACTOR, REQUEST_INTERVAL)
    rtg.run()
