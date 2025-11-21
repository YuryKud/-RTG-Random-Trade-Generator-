import random
import time
import logging
from datetime import datetime
from exchange import BybitAPI


class RandomTradeGenerator:
    def __init__(self, api, symbol, timeframe, range_period, position_size_pct, profit_factor, request_interval):
        """ Инициализация RTG """
        self.api = api
        self.symbol = symbol
        self.timeframe = timeframe
        self.range_period = range_period
        self.position_size_pct = position_size_pct
        self.profit_factor = 1 + (profit_factor / 100)
        self.request_interval = request_interval

    def get_price_range(self):
        """ Получение среднедневного диапазона за указанный период """
        try:
            end_time = int(time.time() * 1000)
            start_time = end_time - (self.range_period * 24 * 60 * 60 * 1000)

            candles = self.api.get_kline_data(
                self.symbol, self.timeframe, start_time, end_time)
            if not candles:
                logging.warning(
                    "Bybit API вернул пустой список свечей для расчета диапазона")
                return None

            candles.reverse()  # Исправление порядка данных
            daily_ranges = [abs(float(candle[2]) - float(candle[3]))
                            for candle in candles]
            avg_range = sum(daily_ranges) / \
                len(daily_ranges) if daily_ranges else 0
            return avg_range
        except Exception as e:
            logging.error(f"Ошибка при расчёте диапазона цен: {e}")
            return None

    def get_position_size(self, last_price):
        """ Расчет размера позиции на основе процента от депозита """
        balance = self.api.get_balance()
        if balance == 0:
            logging.warning("Баланс равен 0, невозможно открыть позицию")
            return None

        position_value = balance * self.position_size_pct
        position_size = position_value / last_price
        return round(position_size, 3)

    def calculate_tp_sl(self, last_price, side):
        """ 
        Расчет уровней T/P и S/L с учетом направления сделки
        """
        avg_range = self.get_price_range()
        if not avg_range:
            logging.warning("Не удалось рассчитать среднедневной диапазон")
            return None, None

        max_range = avg_range * 1  # Ограничение T/P и S/L в 70% от среднего диапазона
        # Стоп-лосс как минимум 2% от цены
        sl = min(max_range, last_price * 0.03)
        tp = sl * self.profit_factor  # Take Profit на PROFIT_FACTOR больше S/L

        # Если SELL, то меняем местами TP и SL
        if side == "Sell":
            tp, sl = last_price - tp, last_price + sl
        else:
            tp, sl = last_price + tp, last_price - sl

        return round(tp, 2), round(sl, 2)

    def execute_trade(self):
        """Основная логика торговли с улучшенной обработкой ошибок"""
        # Настройки повторных попыток
        max_retries = 3
        base_delay = 5  # базовая задержка в секундах

        # 1. Проверка открытых позиций с повторными попытками
        open_positions = None
        for attempt in range(max_retries):
            try:
                open_positions = self.api.get_open_positions(self.symbol)

                # Успешный ответ от API
                if open_positions is not None:
                    break  # выходим из цикла повторных попыток

                # Ошибка соединения (получили None)
                logging.warning(
                    f"Попытка {attempt + 1}/{max_retries}: не удалось получить статус позиций")

            except Exception as e:
                logging.error(
                    f"Ошибка при проверке позиций (попытка {attempt + 1}): {str(e)}")

            # Если были ошибки - делаем задержку перед повторной попыткой
            if attempt < max_retries - 1:
                delay = base_delay * (attempt + 1)  # экспоненциальная задержка
                time.sleep(delay)

        # 2. Окончательная проверка результатов
        if open_positions is None:
            logging.error(
                "Не удалось проверить открытые позиции после всех попыток. Пропускаем цикл.")
            return

        if len(open_positions) > 0:
            logging.info(
                f"Обнаружены открытые позиции: {open_positions}. Торговля не будет выполнена.")
            return

        # 3. Получение рыночных данных
        try:
            start_time = int(time.time() * 1000) - \
                (self.range_period * 60 * 1000)
            end_time = int(time.time() * 1000) - (5 * 60 * 1000)

            logging.info(f"Запрос свечных данных: {self.symbol}, интервал={self.timeframe}, "
                         f"с {datetime.utcfromtimestamp(start_time/1000)} по {datetime.utcfromtimestamp(end_time/1000)} UTC")

            candles = self.api.get_kline_data(
                self.symbol, self.timeframe, start_time, end_time)
            if not candles:
                logging.error("Не удалось получить свечные данные")
                return

            candles.reverse()
            last_price = float(candles[-1][4])
            logging.info(f"Текущая цена: {last_price}")

        except Exception as e:
            logging.error(f"Ошибка при получении рыночных данных: {str(e)}")
            return

        # 4. Расчет параметров сделки
        position_size = self.get_position_size(last_price)
        if position_size is None:
            return

        side = random.choice(["Buy", "Sell"])
        tp, sl = self.calculate_tp_sl(last_price, side)

        if not tp or not sl:
            logging.warning("Не удалось рассчитать TP/SL")
            return

        # 5. Размещение ордера
        logging.info(
            f"Подготовка ордера: {side} {position_size} {self.symbol} | TP: {tp} | SL: {sl}")

        try:
            order_result = self.api.place_order(
                self.symbol,
                side,
                position_size,
                tp=tp,
                sl=sl
            )

            if order_result and order_result.get('retCode') == 0:
                logging.info(f"Ордер успешно размещен: {order_result}")
            else:
                logging.error(f"Ошибка при размещении ордера: {order_result}")

        except Exception as e:
            logging.error(
                f"Критическая ошибка при размещении ордера: {str(e)}")

    def run(self):
        """ Запуск генератора сделок """
        while True:
            self.execute_trade()
            time.sleep(self.request_interval)
