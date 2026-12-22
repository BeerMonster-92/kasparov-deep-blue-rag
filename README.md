# Каспаров и Deep Blue

Поиск по 12 партиям за 1996 и 1997 годы. В каждом из 67 фрагментов есть нотация ходов и оценка Stockfish после каждого полухода с точки зрения белых. Положительные значения означают преимущество белых. Вопрос можно ввести по-русски.

## Запуск в PowerShell

В готовой рабочей папке с установленными моделями достаточно одной команды из корня проекта.

    .venv\Scripts\python local.py

Скрипт на время сеанса запускает две модели на localhost. Enter без текста завершает сеанс. Для повтора четырёх вопросов используйте следующую команду.

    .venv\Scripts\python local.py experiment.py

Результаты нового запуска сохраняются в experiment.md. Исходный отчёт report.md остаётся без изменений.

## Установка на другом компьютере

Использовался Python 3.13 x64. Активация окружения необязательна.

    python -m venv .venv
    .venv\Scripts\python -m pip install -r requirements.txt
    .venv\Scripts\python -m unittest -v

Для локального режима Windows x64 распакуйте [llama.cpp b13604](https://github.com/ggml-org/llama.cpp/releases/download/b13604/llama-b13604-bin-win-cpu-x64.zip) в .venv/llama так, чтобы там лежал llama-server.exe с библиотеками. Положите [Qwen3-Embedding-0.6B Q8_0](https://huggingface.co/Qwen/Qwen3-Embedding-0.6B-GGUF/resolve/main/Qwen3-Embedding-0.6B-Q8_0.gguf) в .venv/emb.gguf и [Qwen2.5-0.5B-Instruct Q4_K_M](https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct-GGUF/resolve/main/qwen2.5-0.5b-instruct-q4_k_m.gguf) в .venv/chat.gguf. Файл local.env содержит только локальные настройки.

## Учебный сервер

Нужен доступ к сети факультета. Если .env отсутствует, создайте .env и укажите ключ и настройки моделей. Проверьте имена моделей у преподавателя. Эмбеддинги и ответы обслуживаются на разных портах. При смене режима сначала пересоберите индекс. Команда заменяет index.json и settings.json, поэтому для независимого эксперимента используйте копию проекта.

    .venv\Scripts\python build_index.py
    .venv\Scripts\python ask.py
    .venv\Scripts\python experiment.py

Если индекса нет, ask.py создаст его автоматически. Чтобы вернуться к локальному режиму после смены моделей, выполните .venv\Scripts\python local.py build_index.py.

## Данные

В [PGN Mentor, Garry Kasparov](https://www.pgnmentor.com/players/Kasparov.zip) отобраны партии, где один из игроков указан как Comp Deep Blue. Они лежат в games.pgn в порядке матчей и туров. Английские обозначения фигур сохранены. Для повторного анализа нужен [Stockfish 17.1](https://github.com/official-stockfish/Stockfish/releases/tag/sf_17.1). В рабочей папке команда выглядит так.

    .venv\Scripts\python prepare.py .venv\base\stockfish\stockfish-windows-x86-64.exe

После изменения корпуса пересоберите индекс. Для обычных вопросов шахматный движок не запускается.
