from fastapi import FastAPI, Response, status
import pandas as pd
from pydantic import BaseModel, Field


app = FastAPI()

# _____________________________ Шаг 0. Общие функции _____________________________

# http://127.0.0.1:8000/
# "Корневая" страница сервиса
@app.get('/')
def root():
    return {'message': 'Сервер работает, всё ок'}


# Проверяем "здоров" ли сервер (работает ли)
@app.get('/health')
def health():
    return {'status': 'ok'}


# http://127.0.0.1:8000/hello/Artem
# Метод: GET
# Сервер возвращает "hello" + path-параметр "name"
# + необязательный (default=False) query-параметр "scream"
@app.get('/hello/{name}')
def hello(name: str | int, scream: bool = False) -> dict:
    message = f'Привет, {name}'
    if scream == True:
        message += '!!!!!!!!!!'
    return {'msg': message}


# Документация Swagger
# http://127.0.0.1:8000/docs

# Документация Redoc (без тестирования, но более простое описание)
# http://127.0.0.1:8000/redoc


# http://127.0.0.1:8000/square/{number}
# Метод: GET
# Сервер возвращает квадрат числа
@app.get('/square/{number}')
def square(number: int):
    return {'value': number, 'result': number ** 2}




# _____________________________ Шаг 1. Кастомные данные _____________________________


# Pydantic модели
# Класс Студент - проверяем значения полей
class Student(BaseModel):
    id: int = Field(ge=1)
    student: str = Field(min_length=1)
    course: int = Field(ge=1, le=4)
    math: int = Field(ge=2, le=5)
    computer_science: int = Field(ge=2, le=5)
    physics: int = Field(ge=2, le=5)



custom_data = [
    {
        'id': 1,
        'student': 'Alex',
        'course': 1,
        'math': 5,
        'computer_science': 4,
        'physics': 5
    },
    {
        'id': 2,
        'student': 'Maria',
        'course': 1,
        'math': 5,
        'computer_science': 5,
        'physics': 5
    },
    {
        'id': 3,
        'student': 'Anna',
        'course': 2,
        'math': 3,
        'computer_science': 4,
        'physics': 3
    },
    {
        'id': 4,
        'student': 'Oleg',
        'course': 2,
        'math': 3,
        'computer_science': 4,
        'physics': 3
    },
    {
        'id': 5,
        'student': 'Daria',
        'course': 1,
        'math': 4,
        'computer_science': 3,
        'physics': 4
    }
]


# http://127.0.0.1:8000/load_data
# Метод: GET
# Сервер возвращает клиенту текущий датасет "custom_data"
@app.get('/load_data')
def get_students():
    return custom_data


# http://127.0.0.1:8000/stats
# Метод: GET
# Сервер отдаёт подготовленную статистику:
# - кол-во записей (length)
# - средние оценки по предметам
@app.get('/stats')
def get_stats():
    df = pd.DataFrame(custom_data)
    stats =  {
        'lenght': len(custom_data),
        'average_grade': df[['math', 'computer_science', 'physics']].mean()
    }
    return stats

# http://127.0.0.1:8000/students
# Метод: POST
# Добавляем новую запись о студенте
# Используем model_dump() для преобразования в Pydantic-объект
@app.post('/students', status_code=201)
def create_student(body: Student):
    record = body.model_dump()
    custom_data.append(record)
    return {'created': record, 'msg': 'запись создана'}

# 'student': name,
# 'course': course,
# 'math': math,
# 'computer_science': computer_science,
# 'physics': physics


# Функция: Ищем студента по айди
def find_student(student_id: int):
    for record in custom_data:
        if record['id'] == student_id:
            return record


# http://127.0.0.1:8000/students/{student_id}
# Метод: DELETE
# Удаляем запись о студенте по id
@app.delete('/students/{student_id}')
def delete_student(student_id: int):
    record = find_student(student_id)
    if record:
        custom_data.remove(record)

    return {'message': 'deleted'}

# http://127.0.0.1:8000/students/{student_id}
# Метод: PUT
# Обновляем полностью (все поля) запись о каком-то студенте
@app.put('/students/{student_id}')
def update_student(student_id: int, body: dict):
    for index, record in enumerate(custom_data):
        if record['id'] == student_id:
            updated_record = {
            'id': student_id,
            'student': body['student'],
            'course': body['course'],
            'math': body['math'],
            'computer_science': body['computer_science'],
            'physics': body['physics']
            }

            custom_data[index] = updated_record


            return {'msg': 'updated'}

# http://127.0.0.1:8000/students/{student_id}
# Метод: PATCH
# Обновляем ЧАСТИЧНО запись о каком-то студенте
@app.patch('/students/{student_id}')
def partial_update_student(student_id: int, body: dict):
    for record in custom_data:
        if record['id'] == student_id:
            for key in list(body.keys()):
                record[key] = body[key]

            return {'msg': 'updated', 'Обновленная запись': record}


# http://127.0.0.1:8000/students
# Метод: OPTIONS
# Получаем методы, доступные по пути http://127.0.0.1:8000/students
@app.options('/students')
def student_options():

    return Response(
        status_code=status.HTTP_200_OK,
        headers={
            'Allow': 'GET, POST, OPTIONS'
        }
    )

# http://127.0.0.1:8000/students/{id}
# Метод: OPTIONS
# Получаем методы, доступные по пути http://127.0.0.1:8000/students/{id}
@app.options('/students/{id}')
def student_with_id_options():

    return Response(
        status_code=status.HTTP_200_OK,
        headers={
            'Allow': 'GET, PUT, PATCH, OPTIONS'
        }
    )
