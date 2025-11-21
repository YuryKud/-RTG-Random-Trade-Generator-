#RTG (Random Trade Generator)

A trading robot for the Bybit platform that implements a random market entry strategy with mathematical risk management.

## 🧠 Operating Principle (Concept)

RTG does not attempt to predict market direction. Instead, it uses two key principles:

1. **Random Entry:** The direction of each trade (Buy or Sell) is chosen randomly (50/50). This removes the emotional and subjective factor from the decision-making process.
2. **Capital Management Discipline:** Position size is strictly calculated as a percentage of the total deposit. This protects capital from significant losses.
3. **Adaptive Risk Management:** Take-Profit and Stop-Loss levels are calculated based on market volatility, making them adaptive to current market conditions.

**Main Hypothesis:** With strict adherence to money management rules and the use of positive mathematical expectation (via the profit factor), a series of random trades can be profitable in the long term.

## ⚙️ How it works (Algorithm)

At each iteration (once every `REQUEST_INTERVAL` seconds), the robot performs the following sequence of actions:

1. **Position Check:**
* The robot requests a list of open positions for the specified instrument (e.g., `BTCUSDT`) from the Bybit exchange.
* **If a position is already open**, the robot skips the cycle and waits for the next iteration. This prevents multiple positions from being opened simultaneously.

2. **Market Data Collection:**
* Historical candlestick data (Kline) is requested to calculate current market volatility.
* The last price of the asset is determined.

3. **Trade Parameter Calculation:**
* **Position Size (`qty`):** Calculated based on a percentage of the available balance (`POSITION_SIZE_PCT`). For example, with a balance of 1000 USDT and `POSITION_SIZE_PCT = 0.01`, 10 USDT will be allocated for the trade.
* **Direction (`side`):** Randomly selected between `"Buy"` and `"Sell"`.
* **Take Profit (`tp`) and Stop Loss (`sl`):**
* First, the **Average True Range (ATR)** for the specified period (`RANGE_PERIOD`) is calculated. This is a measure of volatility.
* Stop Loss is set from at least two values: `(ATR * 1.0)` and `(3% of the price)`. This is a dynamic stop that takes volatility into account but does not exceed a reasonable fixed percentage.
* Take profit is calculated as `Stop Loss * PROFIT_FACTOR`. For example, if `PROFIT_FACTOR = 5`, the take profit will be 5 times the stop loss, creating a positive mathematical expectation.

4. **Placing an order:**
* A market order with calculated parameters is sent to the exchange: direction, quantity, TP, and SL.
* The order is placed as `Market`, which guarantees immediate execution at the current price.

## 📁 Project Structure

* `main.py` - The main executable file. Loads settings from environment variables, initializes the API, and starts the bot.
* `exchange.py` - A module for working with the Bybit exchange. Contains the `BybitAPI` class, which encapsulates all the logic for interacting with the REST API and WebSocket.
* `rtg.py` - The core trading logic. Contains the `RandomTradeGenerator` class, which implements the robot's main algorithm.
* `.env.example` - An example file with environment variables.
* `rtg.log` - Log file (created automatically).

## 🛠 Technical details

### `BybitAPI` class (`exchange.py`)

Enables communication with the Bybit exchange via the official `pybit` library.
* **REST API:** Used to retrieve data (balance, positions, candles) and perform actions (place orders).
* **WebSocket (stub):** The code includes provisions for connecting to a WebSocket to receive real-time data, although it is not actively used in the core logic in the current version. * **Retry mechanism (`retry` decorator):** Critical methods (e.g., `get_open_positions`) are wrapped in a decorator that automatically retries the request if they fail.
* **Error handling:** All methods have exception handling, and errors are logged, ensuring stable operation.

### `RandomTradeGenerator` class (`rtg.py`)

Contains the strategy's business logic.
* `get_price_range()`: Calculates the average daily range (ATR) to determine volatility.
* `get_position_size()`: Calculates position size based on balance and risk.
* `calculate_tp_sl()`: Adaptive calculation of take-profit and stop-loss levels.
* `execute_trade()`: The main method that orchestrates the entire trading cycle. * `run()`: An infinite loop that runs `execute_trade()` at a specified interval.

## ⚙️ Installation and Configuration

1. **Clone the repository:**
```bash
git clone <your-repository-url>
cd rtg
```

2. **Install dependencies:**
```bash
pip install pybit python-dotenv
```

3. **Configure environment variables:**
* Create a `.env` file based on `.env.example`.
* Fill in your actual Bybit keys.

```ini


# RTG (Random Trade Generator)

Торговый робот для платформы Bybit, реализующий стратегию случайных входов в рынок с математическим управлением рисками.

## 🧠 Принцип работы (Концепция)

RTG не пытается предсказать направление рынка. Вместо этого он использует два ключевых принципа:

1.  **Случайный вход:** Направление каждой сделки (Покупка или Продажа) выбирается случайным образом (50/50). Это устраняет эмоциональный и субъективный фактор из процесса принятия решений.
2.  **Дисциплина управления капиталом:** Размер позиции строго рассчитывается как процент от общего депозита. Это защищает капитал от значительных потерь.
3.  **Адаптивный риск-менеджмент:** Уровни тейк-профита (Take-Profit) и стоп-лосса (Stop-Loss) рассчитываются на основе волатильности рынка, что делает их адаптивными к текущим рыночным условиям.

**Основная гипотеза:** При строгом соблюдении правил мани-менеджмента и использовании положительного математического ожидания (через профит-фактор), серия случайных сделок может быть прибыльной в долгосрочной перспективе.

## ⚙️ Как это работает (Алгоритм)

На каждой итерации (раз в `REQUEST_INTERVAL` секунд) робот выполняет следующую последовательность действий:

1.  **Проверка позиции:**
    *   Робот запрашивает у биржи Bybit список открытых позиций по указанному инструменту (например, `BTCUSDT`).
    *   **Если позиция уже открыта** — робот пропускает цикл и ждет следующей итерации. Это предотвращает открытие нескольких позиций одновременно.

2.  **Сбор рыночных данных:**
    *   Запрашиваются исторические свечные данные (Kline) для расчета текущей рыночной волатильности.
    *   Определяется последняя цена актива.

3.  **Расчет параметров сделки:**
    *   **Размер позиции (`qty`):** Рассчитывается на основе процента от доступного баланса (`POSITION_SIZE_PCT`). Например, при балансе 1000 USDT и `POSITION_SIZE_PCT = 0.01`, на сделку будет выделено 10 USDT.
    *   **Направление (`side`):** Случайный выбор между `"Buy"` (Покупка) и `"Sell"` (Продажа).
    *   **Тейк-профит (`tp`) и Стоп-лосс (`sl`):**
        *   Сначала вычисляется **среднедневной ценовой диапазон (Average True Range, ATR)** за указанный период (`RANGE_PERIOD`). Это мера волатильности.
        *   Стоп-лосс устанавливается как минимум из двух значений: `(ATR * 1.0)` и `(3% от цены)`. Это динамический стоп, который учитывает волатильность, но не превышает разумный фиксированный процент.
        *   Тейк-профит рассчитывается как `Стоп-Лосс * PROFIT_FACTOR`. Например, если `PROFIT_FACTOR = 5`, то тейк-профит будет в 5 раз больше стоп-лосса, что создает положительное математическое ожидание.

4.  **Размещение ордера:**
    *   На биржу отправляется рыночный ордер с рассчитанными параметрами: направление, количество, TP и SL.
    *   Ордер размещается как `Market`, что гарантирует немедленное исполнение по текущей цене.

## 📁 Структура проекта

*   `main.py` - Главный запускаемый файл. Загружает настройки из переменных окружения, инициализирует API и запускает робота.
*   `exchange.py` - Модуль для работы с биржей Bybit. Содержит класс `BybitAPI`, который инкапсулирует всю логику взаимодействия с REST API и WebSocket.
*   `rtg.py` - Ядро торговой логики. Содержит класс `RandomTradeGenerator`, который реализует основной алгоритм работы робота.
*   `.env.example` - Пример файла с переменными окружения.
*   `rtg.log` - Файл логов (создается автоматически).

## 🛠 Технические детали

### Класс `BybitAPI` (`exchange.py`)

Обеспечивает связь с биржей Bybit через официальную библиотеку `pybit`.
*   **REST API:** Используется для получения данных (баланс, позиции, свечи) и совершения действий (размещение ордера).
*   **WebSocket (заготовка):** В коде есть задел на подключение к WebSocket для получения данных в реальном времени, хотя в текущей версии он не используется активно в основной логике.
*   **Механизм повтора (`retry` декоратор):** Критичные методы (например, `get_open_positions`) обернуты в декоратор, который автоматически повторяет запрос при сбое.
*   **Обработка ошибок:** Все методы имеют обработку исключений, ошибки логируются, что обеспечивает стабильность работы.

### Класс `RandomTradeGenerator` (`rtg.py`)

Содержит бизнес-логику стратегии.
*   `get_price_range()`: Расчет среднего дневного диапазона (ATR) для определения волатильности.
*   `get_position_size()`: Расчет размера позиции на основе баланса и риска.
*   `calculate_tp_sl()`: Адаптивный расчет уровней тейк-профита и стоп-лосса.
*   `execute_trade()`: Основной метод, orchestrрующий весь цикл торговли.
*   `run()`: Бесконечный цикл, который запускает `execute_trade()` с заданным интервалом.

## ⚙️ Установка и Настройка

1.  **Клонируйте репозиторий:**
    ```bash
    git clone <your-repository-url>
    cd rtg
    ```

2.  **Установите зависимости:**
    ```bash
    pip install pybit python-dotenv
    ```

3.  **Настройте переменные окружения:**
    *   Создайте файл `.env` на основе `.env.example`.
    *   Заполните ваши реальные ключи от Bybit.

    ```ini
    # .env
    API_KEY=your_bybit_api_key_here
    API_SECRET=your_bybit_api_secret_here

    # Настройки торговли
    SYMBOL=BTCUSDT   # Торговый инструмент
    TIMEFRAME=60     # Таймфрейм для анализа в минутах (60 = 1 час)
    RANGE_PERIOD=5   # Период для расчета волатильности (в днях)
    POSITION_SIZE_PCT=0.01 # Размер позиции в % от депозита (1%)
    PROFIT_FACTOR=5  # Целевой профит-фактор (TP/SL = 5)
    REQUEST_INTERVAL=60 # Пауза между проверками в секундах
    ```

## 🚀 Запуск

```bash
python main.py#   - R T G - R a n d o m - T r a d e - G e n e r a t o r - 
 
 
