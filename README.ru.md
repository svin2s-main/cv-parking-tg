<p align="right">
  <a href="./README.md">🇬🇧 English</a>
</p>

# 🅿️ Smart Parking System (YOLOv8 + OpenCV + Telegram Bot)

Интеллектуальная система мониторинга парковочных мест в реальном времени с использованием компьютерного зрения, детектора объектов YOLOv8 и Telegram-бота для мгновенных уведомлений.

![Python](https://img.shields.io/badge/Python-3.10+-blue.svg)
![YOLOv8](https://img.shields.io/badge/Ultralytics-YOLOv8-green.svg)
![OpenCV](https://img.shields.io/badge/OpenCV-4.x-red.svg)
![aiogram](https://img.shields.io/badge/aiogram-3.x-blue.svg)

---

## 🌟 Основные возможности

- **Детекция транспорта в реальном времени** — определение автомобилей, мотоциклов, грузовиков и автобусов с помощью **YOLOv8**.
- **Интерактивная разметка парковочных мест** — удобный инструмент для выделения парковочных зон любой формы прямо на видеопотоке.
- **Точный расчет перекрытия (IoU)** — библиотека `Shapely` вычисляет процент пересечения автомобиля с парковочным местом, исключая ложные срабатывания от проезжающего транспорта.
- **Современный HUD-интерфейс** — полупрозрачная подсветка зон (зелёный — свободно, красный — занято) и информативная панель со статистикой.
- **Асинхронный Telegram-бот (aiogram 3)**:
  - `/status` — получение текущего состояния парковки и свежего кадра с камеры.
  - Автоматические уведомления при освобождении или занятии парковочного места.

---

## 🛠 Технологический стек

- **Язык:** Python 3.10+
- **Computer Vision:** OpenCV, Ultralytics YOLOv8
- **Геометрия:** Shapely
- **Telegram API:** aiogram 3.x
- **Асинхронность:** asyncio

---

## 🚀 Быстрый старт

### 1. Клонирование репозитория

```bash
git clone https://github.com/svin2s-main/cv-parking-tg.git
cd cv-parking-tg
```

### 2. Установка зависимостей

```bash
pip install opencv-python ultralytics shapely aiogram
```

### 3. Разметка парковочных мест

Запустите инструмент разметки:

```bash
python select_roi.py
```

Далее:

1. Нажмите ЛКМ четыре раза по углам парковочного места.
2. Введите название зоны (например, `A1`).
3. Нажмите **S**, чтобы сохранить координаты в `parking_spots.json`.

### 4. Настройка Telegram-бота

Откройте `parking_system.py` и укажите свои параметры:

```python
BOT_TOKEN = "ВАШ_ТОКЕН_БОТА"
CHAT_ID = "ВАШ_CHAT_ID"
STREAM_URL = "http://192.168.1.100:8080/video"
```

### 5. Запуск системы

```bash
python parking_system.py
```

---

## 📸 Скриншоты

- Интерфейс мониторинга
- Ответ на команду `/status` со снимком камеры

<p align="center">
  <img src="./assets/1.jpg" width="400">
  <img src="./assets/2.png" width="400">
</p>

---
## 🎥 Демонстрация

Посмотрите работу системы:

▶️ https://youtu.be/qx8nZ7Aw8h8

---
## 📄 Лицензия

MIT
