"""
Проект: GigaChat_prompt-workflow
Версия: 1.0
Cтатус: Первая Рабочая версия для deploy с Кратким Гайдом 
Модуль: prompt_workflow.py
Разработчик: GEN AI + @AI_NeuroStaff / Dubinin Vladimir

Назначение:
    - Доменная логика работы с шаблоном и промптами.
    - Чтение исходных файлов (template/example_*).
    - Формирование финального промпта и вызов GigaChat.
    - Сохранение текста промпта, отправленного в GigaChat, для отображения в UI.

Глобальные/внешние сущности:
    - st.session_state:
        * template: текст шаблона промпта (из data/template.txt).
        * example_prompt: пример сложного промпта (из data/example_prompt.txt
          и/или вкладки "ПРИМЕР СПЕЦИАЛИСТА").
        * example_description: описание нового промпта (из data/example_description.txt
          и/или вкладки "ОПИСАНИЕ СПЕЦИАЛИСТА").
        * last_built_prompt: последний сформированный и отправленный в GigaChat промпт.
    - DATA_DIR: каталог с файлами data/.
    - generate_reply() из gigachat_client:
        Выполняет реальный запрос к GigaChat SDK по протоколу messages.

Основные функции:
    - init_session_state():
        Загружает шаблон и примеры из файлов, инициализирует состояние.
    - reset_state():
        Полностью сбрасывает состояние к начальному виду.
    - build_gigachat_prompt(template, description, one_shot_example) -> str:
        Формирует текст промпта, который отправляется в GigaChat.
    - generate_new_prompt() -> str:
        Снимает данные из состояния, собирает промпт, вызывает GigaChat и
        возвращает текст нового промпта.
"""

from pathlib import Path
from typing import Final, Optional, Dict, List

import streamlit as st

from gigachat_client import generate_reply

DATA_DIR: Final[Path] = Path("data")


def _load_text(path: Path) -> str:
    """
    Внутренняя утилита чтения файла в UTF-8.

    Параметры:
        - path: путь к файлу.

    Возвращает:
        - Строку с содержимым файла.
    """
    return path.read_text(encoding="utf-8")


def init_session_state() -> None:
    """
    Инициализация начального состояния приложения.

    Функционал:
        - Загружает:
            * data/template.txt → st.session_state["template"]
            * data/example_prompt.txt → st.session_state["example_prompt"]
            * data/example_description.txt → st.session_state["example_description"]
        - Очищает:
            * st.session_state["last_built_prompt"].

    Использование:
        - Вызывается в app.main() при первом запуске и при сбросе состояния.
    """
    template = _load_text(DATA_DIR / "template.txt")
    example_prompt = _load_text(DATA_DIR / "example_prompt.txt")
    example_description = _load_text(DATA_DIR / "example_description.txt")

    st.session_state["template"] = template
    st.session_state["example_prompt"] = example_prompt
    st.session_state["example_description"] = example_description
    st.session_state["last_built_prompt"] = ""


def reset_state() -> None:
    """
    Полный сброс состояния к начальному виду.

    Функционал:
        - Делегирует работу init_session_state().

    Использование:
        - Вызывается из app.main() при нажатии кнопки "СНАЧАЛА".
    """
    init_session_state()


def build_gigachat_prompt(
    template: str,
    description: str,
    one_shot_example: str,
) -> str:
    """
    Формирование промпта для GigaChat.

    Текущая логика:
        - Собирает многоагентный промпт на основе:
            * базового template,
            * пользовательского description,
            * one_shot_example в качестве примера.
        - Добавляет фиксированные инструкции по разработке многоагентного AI-промпта.

    Параметры:
        - template: базовый текст шаблона промпта.
        - description: описание нового виртуального специалиста/промпта.
        - one_shot_example: пример похожего промпта (one-shot).

    Возвращает:
        - Строку, которая будет передана как содержимое user-сообщения в GigaChat.
    """
    return (
        f"{template}\n"
        f"Разработай Многоагентный AI-промпт\n"
        f"{description}\n\n"
        f"Обязательно заканчивай разделом Начало работы\n\n"
        f"Вот тебе для примера похожий промпт {one_shot_example}"
    )


def generate_new_prompt() -> str:
    """
    Оркестрация генерации нового промпта через GigaChat.

    Функционал:
        - Читает из st.session_state:
            * template
            * example_description
            * example_prompt
        - Формирует промпт через build_gigachat_prompt().
        - Сохраняет сформированный промпт в st.session_state["last_built_prompt"].
        - Формирует список messages в формате клиента GigaChat.
        - Вызывает generate_reply() и возвращает текст ответа модели.

    Возвращает:
        - Новый промпт (строка), либо сообщение об ошибке.
    """
    template = st.session_state.get("template", "")
    description = st.session_state.get("example_description", "")
    one_shot_example = st.session_state.get("example_prompt", "")

    gigachat_prompt = build_gigachat_prompt(
        template=template,
        description=description,
        one_shot_example=one_shot_example,
    )

    # сохраняем текст отправленного промпта для отображения в UI
    st.session_state["last_built_prompt"] = gigachat_prompt

    messages: List[Dict[str, str]] = [
        {"role": "user", "content": gigachat_prompt}
    ]

    system_prompt: Optional[str] = None
    model_params: Optional[Dict[str, float]] = None
    model_name: Optional[str] = None

    try:
        new_prompt_text = generate_reply(
            messages=messages,
            model_params=model_params,
            system_prompt=system_prompt,
            model_name=model_name,
        )
    except Exception as exc:
        msg = str(exc)
        if "429" in msg or "Too Many Requests" in msg:
            new_prompt_text = (
                "GigaChat вернул ошибку 429 (Too Many Requests): превышен лимит запросов.\n"
                "Подожди 1–2 минуты и попробуй снова."
            )
        else:
            new_prompt_text = f"Ошибка при вызове GigaChat: {exc}"

    return new_prompt_text
