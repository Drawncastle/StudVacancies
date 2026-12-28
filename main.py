
from pathlib import Path
from typing import Literal, Optional

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel


app = FastAPI(
    title="СтудВакансии API",
    description="Прототип каталога вакансий для студентов",
    version="0.3.0"
)


# ДАННЫЕ ДЛЯ ПРОВЕРКИ РАБОТЫ ПРОТОТИПА

vacancies = [
    {
        "vacancy_id": 1,
        "title": "Стажёр-аналитик",
        "direction": "Аналитика",
        "experience_level": "Без опыта",
        "work_format": "Удалённо",
        "employment_type": "Стажировка"
    },
    {
        "vacancy_id": 2,
        "title": "Junior Python-разработчик",
        "direction": "Разработка",
        "experience_level": "От 1 года",
        "work_format": "Гибрид",
        "employment_type": "Полная занятость"
    },
    {
        "vacancy_id": 3,
        "title": "Стажёр-разработчик",
        "direction": "Разработка",
        "experience_level": "Без опыта",
        "work_format": "Удалённо",
        "employment_type": "Стажировка"
    },
    {
        "vacancy_id": 4,
        "title": "Младший бизнес-аналитик",
        "direction": "Аналитика",
        "experience_level": "От 1 года",
        "work_format": "Офис",
        "employment_type": "Полная занятость"
    }
]


# МОДЕЛЬ ВХОДНЫХ ДАННЫХ И ПРОВЕРКА ПАРАМЕТРОВ

class FilterRequest(BaseModel):
    direction: Optional[Literal["Аналитика", "Разработка"]] = None
    experience_level: Optional[
        Literal["Без опыта", "От 1 года", "От 3 лет"]
    ] = None
    work_format: Optional[
        Literal["Удалённо", "Гибрид", "Офис"]
    ] = None
    employment_type: Optional[
        Literal["Стажировка", "Частичная занятость", "Полная занятость"]
    ] = None
    search: Optional[str] = None


# VACANCY REPOSITORY — получение данных

class VacancyRepository:

    def get_all(self):
        return vacancies

    def get_by_id(self, vacancy_id: int):
        for vacancy in vacancies:
            if vacancy["vacancy_id"] == vacancy_id:
                return vacancy
        return None


# REQUIREMENT FILTER — применение фильтров

# REQUIREMENT FILTER — применение фильтров

class RequirementFilter:

    def matches(self, vacancy, filters: FilterRequest):
        if (
            filters.direction is not None
            and vacancy["direction"] != filters.direction
        ):
            return False

        if (
            filters.experience_level is not None
            and vacancy["experience_level"] != filters.experience_level
        ):
            return False

        if (
            filters.work_format is not None
            and vacancy["work_format"] != filters.work_format
        ):
            return False

        if (
            filters.employment_type is not None
            and vacancy["employment_type"] != filters.employment_type
        ):
            return False

        if (
            filters.search is not None
            and filters.search.lower() not in vacancy["title"].lower()
        ):
            return False

        return True

    def apply(self, vacancy_list, filters: FilterRequest):
        return [
            vacancy
            for vacancy in vacancy_list
            if self.matches(vacancy, filters)
        ]


# SEARCH SERVICE — организация процесса поиска

class SearchService:

    def __init__(self):
        self.repository = VacancyRepository()
        self.requirement_filter = RequirementFilter()

    def search(self, filters: FilterRequest):
        all_vacancies = self.repository.get_all()
        return self.requirement_filter.apply(all_vacancies, filters)


repository = VacancyRepository()
search_service = SearchService()


# API CONTROLLER — обработка HTTP-запросов

@app.get("/vacancies")
def get_vacancies(search: Optional[str] = None):
    result = repository.get_all()

    if search:
        result = [
            vacancy for vacancy in result
            if search.lower() in vacancy["title"].lower()
        ]

    return {
        "items": result,
        "total": len(result)
    }


@app.get("/vacancies/{vacancy_id}")
def get_vacancy(vacancy_id: int):
    vacancy = repository.get_by_id(vacancy_id)

    if vacancy is None:
        raise HTTPException(
            status_code=404,
            detail="Вакансия не найдена"
        )

    return vacancy


@app.post("/vacancies/filter")
def filter_vacancies(filters: FilterRequest):
    result = search_service.search(filters)

    return {
        "items": result,
        "total": len(result)
    }

# ПОДКЛЮЧЕНИЕ ВЕБ-ИНТЕРФЕЙСА

STATIC_DIR = Path(__file__).resolve().parent / "static"

app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")


@app.get("/", include_in_schema=False)
def index():
    return FileResponse(STATIC_DIR / "index.html")
