"""
Проект: GigaChat_prompt-workflow
Версия: 1.0
Cтатус: Первая Рабочая версия для deploy с Кратким Гайдом 
Модуль: config.py
Разработчик: GEN AI + @AI_NeuroStaff / Dubinin Vladimir

Назначение:
    - Хранение базовых настроек проекта и параметров модели GigaChat.
    - Переиспользование конфигурации в других модулях (gigachat_client.py, при желании — в app.py).

Переменные:
    - PROJECT_NAME: str
        Человекочитаемое название проекта.
    - PROJECT_VERSION: str
        Текущая версия проекта.
    - DEFAULT_SYSTEM_PROMPT: str
        Базовый системный промпт для LLM по умолчанию.
    - DEFAULT_MODEL_PARAMS: dict
        Параметры модели GigaChat по умолчанию:
        * temperature: "температура" выборки (0–1).
        * max_tokens: максимальное число генерируемых токенов.
"""

PROJECT_NAME: str = "GigaChat_prompt-workflow"
PROJECT_VERSION: str = "0.0"

DEFAULT_SYSTEM_PROMPT: str = (
    "Ты умный и лаконичный ассистент по проектированию промптов. "
    "Отвечай чётко и по сути, помогая улучшать многоагентные AI-промпты."
)

DEFAULT_MODEL_PARAMS: dict = {
    "temperature": 0.1,
    "max_tokens": 28000,
}
