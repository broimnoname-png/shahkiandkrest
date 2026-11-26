# Шахматы и шашки на Python (Android .apk)

Проект на **Kivy** с 5 ботами разной сложности. Работает на Android (`.apk`). iOS не поддерживается (как и просили).

## Структура файлов
```
main.py          — приложение и интерфейс (Kivy)
games.py         — логика шахмат и шашек (ходы, взятия, мат/пат)
ai.py            — 5 ботов (случайный → минимакс с α-β отсечением)
buildozer.spec   — настройки сборки APK
requirements.txt — зависимости
```

## Уровни ботов
| Уровень | Имя | Как думает |
|---------|-----|------------|
| 1 | Новичок | Случайный ход |
| 2 | Любитель | Жадный (лучший по материалу) |
| 3 | Средний | Минимакс глубина 2 |
| 4 | Мастер | Минимакс глубина 3 + α-β |
| 5 | Гроссмейстер | Минимакс глубина 4 + α-β |

## Как запустить на компе (Windows)
Нужен Python 3.8+.

```powershell
pip install -r requirements.txt
python main.py
```

## Как собрать .apk для Android

**Важно:** Buildozer не работает на Windows напрямую. Нужен Linux. Самый простой путь на Windows — **WSL2**.

### 1. Установите WSL2
```
wsl --install
```
Перезагрузите компьютер, запустите Ubuntu из меню Пуск.

### 2. В терминале Ubuntu установите инструменты сборки
```bash
sudo apt update
sudo apt install -y python3-pip openjdk-17-jdk wget git unzip zip gcc \
    libsdl2-dev libsdl2-image-dev libsdl2-mixer-dev libsdl2-ttf-dev \
    libportmidi-dev libswscale-dev libavformat-dev libavcodec-dev zlib1g-dev \
    libgstreamer1.0 gstreamer1.0-plugins-base gstreamer1.0-plugins-good

pip3 install --user buildozer cython
export PATH="$HOME/.local/bin:$PATH"
```

### 3. Скопируйте проект в WSL
На Windows откройте папку проекта, в адресной строке Проводника наберите `\\wsl$` и скопируйте все файлы (`main.py`, `games.py`, `ai.py`, `buildozer.spec`, `requirements.txt`) в домашнюю папку Ubuntu, например `~/chesscheckers`.

### 4. Соберите APK
```bash
cd ~/chesscheckers
buildozer -v android debug
```

Готовый файл появится в папке `bin/`:
```
chesscheckers-1.0-armeabi-v7a-debug.apk
```

### 5. Установите на телефон
- Перекиньте `.apk` на телефон (Bluetooth, Telegram, USB, Google Drive).
- На телефоне включите **установку из неизвестных источников**.
- Откройте файл и установите.

## Альтернатива без WSL (онлайн)
Можно собрать APK в **Google Colab** или через **GitHub Actions** — загрузите код в репозиторий, добавьте workflow со сборкой `buildozer android debug`, и APK будет готов к скачиванию.

## Особенности (прототип)
- Шахматы: без рокировки и взятия на проходе (можно доработать).
- Шашки: русские правила (обязательная взять, дамки ходят по диагонали, взятие назад разрешено).
- Интерфейс подстраивается под размер экрана телефона.

Если нужно — добавлю онлайн-игру, сохранение партий или звуки.