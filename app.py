"""
Проект: GigaChat_prompt-workflow
Версия: 1.0
Cтатус: Первая Рабочая версия для deploy с Кратким Гайдом 
Модуль: app.py
Разработчик: GEN AI + @AI_NeuroStaff / Dubinin Vladimir

Назначение:
    - Точка входа Streamlit-приложения.
    - Организация UI: вкладки, текстовые поля, кнопки.
    - Управление состоянием через st.session_state.
    - Вызов доменной логики из prompt_workflow.py.

Сущности st.session_state:
    - template: строка-шаблон промпта (для build_gigachat_prompt).
    - example_prompt: one-shot пример (вкладка "ПРИМЕР СПЕЦИАЛИСТА").
    - example_description: описание (вкладка "ОПИСАНИЕ СПЕЦИАЛИСТА").
    - last_built_prompt: последний промпт, отправленный в GigaChat
      (используется для вкладки "Краткий Гайд" при необходимости).
    - generated_prompt_buffer: последний сгенерированный промпт
      (отображается во вкладке "НОВЫЙ СПЕЦИАЛИСТ").
    - initialized: флаг первичной инициализации.
"""

import streamlit as st

from prompt_workflow import (
    init_session_state,
    reset_state,
    generate_new_prompt,
)


def main() -> None:
    """
    Главная функция Streamlit-приложения.

    Функционал:
        - Настраивает страницу.
        - Инициализирует состояние при первом запуске.
        - Создаёт вкладки и кнопки управления.
        - Обрабатывает события:
            * "СНАЧАЛА" — сброс состояния.
            * "СГЕНЕРИРОВАТЬ" — запуск генерации нового промпта через GigaChat.
    """
    st.set_page_config(
        page_title="GigaChat Prompt Workflow Generator",
        layout="wide",
    )

    # инициализация состояния при первом запуске
    if "initialized" not in st.session_state:
        init_session_state()
        st.session_state["initialized"] = True

    # буфер для вывода сгенерированного промпта
    if "generated_prompt_buffer" not in st.session_state:
        st.session_state["generated_prompt_buffer"] = ""

    st.title(
        "Генератор Виртуальных Специалистов v00"
    )

    col_generate, col_reset = st.columns([3, 1])
    with col_generate:
        generate_clicked = st.button("СГЕНЕРИРОВАТЬ")
    with col_reset:
        reset_clicked = st.button("СНАЧАЛА")

    if reset_clicked:
        reset_state()
        st.session_state["generated_prompt_buffer"] = ""

    tab_example, tab_description, tab_new_prompt, tab_guide = st.tabs(
        ["ПРИМЕР СПЕЦИАЛИСТА", "ОПИСАНИЕ СПЕЦИАЛИСТА", "НОВЫЙ СПЕЦИАЛИСТ", "Краткий Гайд"]
    )

    # 1. ПРИМЕР СПЕЦИАЛИСТА
    with tab_example:
        st.subheader("One-shot пример сложного промпта")
        example_prompt_value = st.text_area(
            label="Prompt_for_Example",
            value=st.session_state.get("example_prompt", ""),
            height=400,
        )
        st.session_state["example_prompt"] = example_prompt_value

    # 2. ОПИСАНИЕ СПЕЦИАЛИСТА
    with tab_description:
        st.subheader("Описание, по которому генерируется новый промпт")
        example_description_value = st.text_area(
            label="Description_for_Prompt",
            value=st.session_state.get("example_description", ""),
            height=400,
        )
        st.session_state["example_description"] = example_description_value

    # 3. НОВЫЙ СПЕЦИАЛИСТ — показывает сгенерированный промпт
    with tab_new_prompt:
        st.subheader("Новый сгенерированный промпт")
        current_value = st.session_state.get("generated_prompt_buffer", "")
        st.text_area(
            label="New_Prompt",
            value=current_value,
            height=400,
        )

    # 4. Краткий Гайд
    with tab_guide:
        st.subheader("Краткий гайд по использованию")
        st.text_area(
            label="Guide",
            value=(
                "0. Использование очень простое — во вкладку «ОПИСАНИЕ СПЕЦИАЛИСТА» "
                "введите описание, похожее на пример.\n"
                "После нажатия кнопки «СГЕНЕРИРОВАТЬ» во вкладке «НОВЫЙ СПЕЦИАЛИСТ» "
                "появится готовый промт.\n"
                "Кнопка «СНАЧАЛА» возвращает приложение в исходное состояние.\n\n"
                "1. Промт в чат модели копируем и запускаем с раздела Роль и Пользователь. "
                "Даже при хорошем описании итоговый рабочий промт получается не с первого раза — экспериментируйте.\n\n"
                "2. Шаблон в системе урезанный, версия 0.0 beta. Форма работает с GigaChat, "
                "на моделях DeepSeek/GPT контекст промтов получается шире, "
                "обычно промт вырастает до 15–20 страниц.\n\n"
                "3. За разработкой профессиональных виртуальных экспертов и пожеланиями\замечаниями для улучшений в работе" 
                "обращаться в Telegram: @AI_NeuroStaff.\n\n"
                "4. В планах версии 1.0 — расширенный шаблон и режим авто-тестирования для автоматического улучшения промта.\n\n"
                "5. Теория: https://tenchat.ru/media/4275676-a-chto-yesli-vash-luchshiy-sotrudnik--eto-ne-chelovek-a-sgenerirovanniy-promt\n\n"
                "2025\n"
                "© Дубинин Владимир\n"
                "ОГРНИП 325180000101289\n"
                "г. Старый Оскол\n"
            ),
            height=400,
        )

    # обработка кнопки "СГЕНЕРИРОВАТЬ": обновляем только буфер
    if generate_clicked:
        new_prompt_text = generate_new_prompt()
        st.session_state["generated_prompt_buffer"] = new_prompt_text
        st.rerun()


if __name__ == "__main__":
    main()
