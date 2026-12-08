import streamlit as st
import pandas as pd
import requests
import json

# _____________________________ Шаг 0. Настройка _____________________________

# Задаем адрес API нашего бэкенда (сейчас это localhost)
API_URL='http://127.0.0.1:8000'


# _____________________________ Шаг 1. Данные _____________________________


st.title('Главная страница')

# Функция для получения данных с бэкенда
# http://127.0.0.1:8000/load_data
def get_data():
    response = requests.get(f'{API_URL}/load_data')
    return response.json()


def get_stats():
    response = requests.get(f'{API_URL}/stats')
    return response.json()

# Флаг для отображения / скрытия данных
if 'show_data' not in st.session_state:
    st.session_state['show_data'] = False

# Функции, меняющие этот флаг на True / False при нажатии кнопки
def show_data():
    st.session_state['show_data'] = True

def hide_data():
    st.session_state['show_data'] = False

# Кнопки, вызывающие функции, меняющие флаг
col1, col2 = st.columns(2)
with col1:
    st.button(
        label='Показать данные',
        on_click=show_data,
        width='stretch'
    )

with col2:
    st.button(
        label='Скрыть данные',
        on_click=hide_data,
        width='stretch'
    )


# Проверка: если флаг == True, то отображаем данные
if st.session_state.get('show_data', False):
    data = pd.DataFrame(get_data())
    st.dataframe(data)


# Отдельная кнопка отображения дополнительной статистики
if st.button(label='Отобразить статистику'):
    data = get_stats()
    st.dataframe(data)


# _____________________________ Шаг 2. CRUD-операции _____________________________
# Реализуем CRUD - методы (Create, Read, Update, Delete)

# Create = POST
# Read = GET
# Update = PUT | PATCH
# Delete = Delete

# Раскрывающийся блок
with st.expander('CRUD - операции'):

    # Получаем актуальные данные
    records = get_data()
    record_by_id = {r['id']: r for r in records} # Создаём актуальный словарь с id
    students_ids = list(record_by_id.keys()) # Создаём список айди студентов

    # Создаем для каждого метода свою вкладку
    tab_post, tab_delete, tab_put, tab_patch, tab_options = st.tabs(
        ['POST', 
         'DELETE', 
         'PUT',
         'PATCH',
         'OPTIONS',
         ]
    )
    # Метод POST: Добавлени новой записи 
    with tab_post:
        with st.form('Добавить запись (CREATE)'):  # Пользователь вводит данные в форму
            new_id = max(students_ids, default=0) + 1
            name = st.text_input('Имя')
            course = st.number_input('Курс', 1, 4)
            math = st.number_input('Математика', 2, 5)
            computer_science = st.number_input('Программирование', 2, 5)
            physics = st.number_input('Физика', 2, 5)

            if st.form_submit_button('POST'): # И отправляет нажатием на кнопку
                data = {
                        'id': new_id,
                        'student': name,
                        'course': course,
                        'math': math,
                        'computer_science': computer_science,
                        'physics': physics
                        }

                # Отправка запроса с фронтенда на бэкенд
                r = requests.post(f'{API_URL}/students',
                            json=data
                            )
                
                st.write(r.status_code)
                st.write(r.json())

                if not r.status_code == 201:
                    st.error(r.json())

    # Метод DELETE: Удаление записи
    with tab_delete:
        with st.form('Удалить запись (DELETE)'):
            target = st.selectbox(
                'Запись для удаления',
                students_ids
            )

            if st.form_submit_button('DELETE'):
                r = requests.delete(
                f'{API_URL}/students/{target}'
            )

                st.write(r.status_code)

    # Метод PUT: Обновление существующей записи
    with tab_put:
        id = st.selectbox(
                        'Запись для обновления',
                        students_ids
                    )
        with st.form('Обновить запись (PUT)'):
            record = record_by_id[id]
            name = st.text_input('Имя', record['student'])
            course = st.number_input('Курс', 1, 4, record['course'])
            math = st.number_input('Математика', 2, 5, record['math'])
            computer_science = st.number_input('Программирование', 2, 5, record['computer_science'])
            physics = st.number_input('Физика', 2, 5, record['physics'])

            if st.form_submit_button('PUT'):

                data = {
                        'student': name,
                        'course': course,
                        'math': math,
                        'computer_science': computer_science,
                        'physics': physics
                        }

                r = requests.put(
                    f'{API_URL}/students/{id}',
                    json=data
                )

                st.write(r.json())

    # Метод PATCH: Частичное обновление существующей записи 
    with tab_patch:
        id = st.selectbox(
                            'Частичное обновление',
                            students_ids
                        )
        with st.form('Частичное обновление (PATCH)'):

            record = record_by_id[id]
            name = st.text_input('Имя', record['student'])
            course = st.number_input('Курс', 1, 4, record['course'])
            math = st.number_input('Математика', 2, 5, record['math'])
            computer_science = st.number_input('Программирование', 2, 5, record['computer_science'])
            physics = st.number_input('Физика', 2, 5, record['physics'])

            if st.form_submit_button('PATCH'):
                data = {}
                if name != record['student']:
                    data['student'] = name
                if course != record['course']: 
                    data['course'] = course 
                if math != record['math']: 
                    data['math'] = math  
                if computer_science != record['computer_science']: 
                    data['computer_science'] = computer_science  
                if physics != record['physics']: 
                    data['physics'] = physics 
                if not data:
                    st.warning('Изменений не обнаружено')
                else:
                    st.json(data)

                    r = requests.patch(
                        f'{API_URL}/students/{id}',
                        json=data
                    )

                    st.write(r.json())

    # Метод OPTIONS: Список доступных методов эндпоинта 
    with tab_options:

        endpoint = st.selectbox(
            'Выберите entpoint',
            [
                '/students',
                '/students/1'
            ]
        )

        if st.button('OPTIONS'):
            r = requests.options(
                f'{API_URL}{endpoint}'
            )

            st.write(r.headers)
            st.write(f'Доступные методы: {r.headers.get("Allow")}')

        