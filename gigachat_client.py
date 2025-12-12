"""
Проект: GigaChat_prompt-workflow
Версия: 1.0
Cтатус: Первая Рабочая версия для deploy с Кратким Гайдом 
Модуль: gigachat_client.py
Разработчик: GEN AI + @AI_NeuroStaff / Dubinin Vladimir

Назначение:
    - Обёртка над GigaChat API через официальный Python-SDK.
    - Чтение параметров подключения (credentials, scope, модель, сертификат)
      из переменных окружения и/или st.secrets.
    - Предоставление функции generate_reply для получения ответа модели
      по протоколу messages + optional system_prompt + model_params.

Глобальные/внешние сущности:
    - Переменные окружения (опционально):
        * GIGACHAT_CREDENTIALS: str
            Ключ/пара client_id:client_secret или иной формат, зависящий от GigaChat.
        * GIGACHAT_SCOPE: str
            Область доступа (например, "GIGACHAT_API_PERS").
        * GIGACHAT_MODEL: str
            Имя модели по умолчанию (например, "GigaChat-2").
        * GIGACHAT_CA_BUNDLE_FILE: str
            Путь к файлу корневого сертификата НУЦ Минцифры.
    - st.secrets (опционально, если приложение запущено в Streamlit и secrets настроены):
        * st.secrets["gigachat"] = {
              "credentials": "...",
              "scope": "...",
              "model": "...",
              "ca_bundle_file": "..."
          }
      Эти значения имеют приоритет над переменными окружения.
    - DEFAULT_MODEL_PARAMS из config:
        Параметры модели по умолчанию.

Основные функции:
    - _get_settings_from_env() -> dict:
        Читает настройки GigaChat из переменных окружения.
    - _get_settings_from_streamlit() -> dict:
        При наличии st.secrets читает настройки из секции "gigachat".
    - _resolve_settings() -> dict:
        Объединяет настройки из окружения и st.secrets (приоритет у st.secrets).
    - _create_client() -> GigaChat:
        Создаёт и возвращает клиент SDK GigaChat с учётом сертификата.
    - generate_reply(messages, model_params=None, system_prompt=None, model_name=None) -> str:
        Формирует запрос к GigaChat и возвращает текст ответа модели.
        Вызывается из prompt_workflow.generate_new_prompt().
"""

from typing import List, Dict, Optional

import os
import requests  # для проверки сертификата

try:
    import streamlit as st  # для чтения st.secrets, если запущено в Streamlit
except ImportError:
    st = None  # type: ignore

from gigachat import GigaChat
from gigachat.models import Chat, Messages, MessagesRole

from config import DEFAULT_MODEL_PARAMS


def _get_settings_from_env() -> dict:
    """
    Прочитать настройки GigaChat из переменных окружения.

    Ожидаемые переменные:
        - GIGACHAT_CREDENTIALS
        - GIGACHAT_SCOPE
        - GIGACHAT_MODEL
        - GIGACHAT_CA_BUNDLE_FILE

    Возвращает:
        - dict с ключами: credentials, scope, model, ca_bundle_file.
    """
    return {
        "credentials": os.environ.get("GIGACHAT_CREDENTIALS"),
        "scope": os.environ.get("GIGACHAT_SCOPE"),
        "model": os.environ.get("GIGACHAT_MODEL", "GigaChat-2"),
        "ca_bundle_file": os.environ.get("GIGACHAT_CA_BUNDLE_FILE"),
    }


def _get_settings_from_streamlit() -> dict:
    """
    Прочитать настройки GigaChat из st.secrets, если приложение
    запущено в контексте Streamlit и secrets настроены.

    Ожидаемый формат:
        st.secrets["gigachat"] = {
            "credentials": "...",
            "scope": "...",
            "model": "...",
            "ca_bundle_file": "..."
        }

    Возвращает:
        - dict с теми же ключами, что и _get_settings_from_env().
    """
    if st is None or "gigachat" not in st.secrets:
        return {}

    cfg = st.secrets["gigachat"]
    return {
        "credentials": cfg.get("credentials"),
        "scope": cfg.get("scope"),
        "model": cfg.get("model", "GigaChat-2"),
        "ca_bundle_file": cfg.get("ca_bundle_file"),
    }


def _resolve_settings() -> dict:
    """
    Объединить настройки из st.secrets и переменных окружения.

    Приоритет:
        1) st.secrets["gigachat"] (если доступны)
        2) переменные окружения

    Возвращает:
        - dict с ключами: credentials, scope, model, ca_bundle_file.
    """
    settings = _get_settings_from_env()
    if st is not None:
        secrets_settings = _get_settings_from_streamlit()
        for key, value in secrets_settings.items():
            if value is not None:
                settings[key] = value
    return settings


def _create_client() -> GigaChat:
    """
    Создать клиент GigaChat SDK с учётом сертификата НУЦ Минцифры.

    Функционал:
        - Берёт настройки через _resolve_settings().
        - При наличии ca_bundle_file выполняет тестовый HTTPS-запрос
          для проверки корректности сертификата.
        - Создаёт экземпляр GigaChat с verify_ssl_certs=True.

    Возвращает:
        - Инициализированный объект GigaChat.

    Исключения:
        - RuntimeError, если не заданы credentials или scope.
        - RuntimeError в случае ошибок проверки SSL-сертификата.
    """
    settings = _resolve_settings()

    credentials = settings.get("credentials")
    scope = settings.get("scope")
    model = settings.get("model", "GigaChat-2")
    ca_bundle_file = settings.get("ca_bundle_file")

    if not credentials or not scope:
        raise RuntimeError(
            "Не заданы параметры GigaChat (credentials/scope). "
            "Укажите их в st.secrets['gigachat'] или в переменных окружения."
        )

    # Проверка SSL-сертификата (опционально, но полезно)
    test_url = "https://gigachat.devices.sberbank.ru"
    try:
        requests.get(test_url, timeout=5, verify=ca_bundle_file)
    except requests.exceptions.SSLError as ssl_err:
        raise RuntimeError(
            f"Ошибка проверки SSL-сертификата GigaChat. "
            f"Проверь ca_bundle_file='{ca_bundle_file}': {ssl_err}"
        ) from ssl_err
    except Exception:
        # другие ошибки здесь не критичны
        pass

    client = GigaChat(
        credentials=credentials,
        scope=scope,
        model=model,
        ca_bundle_file=ca_bundle_file,
        verify_ssl_certs=True,
    )
    return client


def generate_reply(
    messages: List[Dict[str, str]],
    model_params: Optional[Dict[str, float]] = None,
    system_prompt: Optional[str] = None,
    model_name: Optional[str] = None,
) -> str:
    """
    Сгенерировать ответ от GigaChat.

    Параметры:
        - messages:
            Список словарей вида:
                {"role": "user" | "assistant" | "system", "content": "..."}.
        - model_params:
            Параметры модели (temperature, max_tokens и т.п.).
            Если None — используются DEFAULT_MODEL_PARAMS из config.
        - system_prompt:
            Дополнительный системный промпт; добавляется первым сообщением.
        - model_name:
            Имя модели ("GigaChat-2", "GigaChat-2-Pro", "GigaChat-2-Max").
            Если None — берётся модель из настроек (_resolve_settings()).

    Возвращает:
        - Строку с текстом ответа модели.

    Использование:
        - Вызывается из prompt_workflow.generate_new_prompt().
    """
    if model_params is None:
        model_params = DEFAULT_MODEL_PARAMS.copy()

    settings = _resolve_settings()
    effective_model_name = model_name or settings.get("model", "GigaChat-2")

    # Формируем список Messages для SDK
    sdk_messages: List[Messages] = []

    if system_prompt:
        sdk_messages.append(
            Messages(
                role=MessagesRole.SYSTEM,
                content=system_prompt,
            )
        )

    for m in messages:
        role_str = m.get("role", "user")
        if role_str == "user":
            role = MessagesRole.USER
        elif role_str == "assistant":
            role = MessagesRole.ASSISTANT
        elif role_str == "system":
            role = MessagesRole.SYSTEM
        else:
            role = MessagesRole.USER

        sdk_messages.append(
            Messages(
                role=role,
                content=m.get("content", ""),
            )
        )

    payload = Chat(
        messages=sdk_messages,
        temperature=model_params.get("temperature", 0.5),
        max_tokens=model_params.get("max_tokens", 1024),
        model=effective_model_name,
    )

    client = _create_client()
    response = client.chat(payload)
    reply_text = response.choices[0].message.content
    return reply_text
