import pytest
from pydantic import ValidationError

from main import FilterRequest, RequirementFilter, vacancies


@pytest.fixture
def requirement_filter():
    return RequirementFilter()


def test_empty_filters_return_all_vacancies(requirement_filter):
    filters = FilterRequest()

    result = requirement_filter.apply(vacancies, filters)

    assert len(result) == 4


def test_filter_by_direction(requirement_filter):
    filters = FilterRequest(direction="Аналитика")

    result = requirement_filter.apply(vacancies, filters)

    assert [item["vacancy_id"] for item in result] == [1, 4]


def test_filter_by_experience(requirement_filter):
    filters = FilterRequest(experience_level="Без опыта")

    result = requirement_filter.apply(vacancies, filters)

    assert [item["vacancy_id"] for item in result] == [1, 3]


def test_combined_filters_use_and_logic(requirement_filter):
    filters = FilterRequest(
        direction="Аналитика",
        experience_level="Без опыта",
        work_format="Удалённо",
        employment_type="Стажировка"
    )

    result = requirement_filter.apply(vacancies, filters)

    assert [item["vacancy_id"] for item in result] == [1]


def test_search_works_with_direction_filter(requirement_filter):
    filters = FilterRequest(
        direction="Аналитика",
        search="стажёр"
    )

    result = requirement_filter.apply(vacancies, filters)

    assert [item["vacancy_id"] for item in result] == [1]


def test_no_matching_vacancies(requirement_filter):
    filters = FilterRequest(
        direction="Разработка",
        work_format="Офис"
    )

    result = requirement_filter.apply(vacancies, filters)

    assert result == []


def test_invalid_direction_is_rejected():
    with pytest.raises(ValidationError):
        FilterRequest(direction="Дизайн")
