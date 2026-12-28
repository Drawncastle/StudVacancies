
const form = document.getElementById("filters");
const vacancyList = document.getElementById("vacancies");
const statusText = document.getElementById("status");
const catalog = document.getElementById("catalog");
const details = document.getElementById("details");

// Получение списка вакансий
async function loadVacancies(filters = null) {
    statusText.textContent = "Загрузка...";
    vacancyList.replaceChildren();

    try {
        let response;

        if (filters === null) {
            response = await fetch("/vacancies");
        } else {
            response = await fetch("/vacancies/filter", {
                method: "POST",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify(filters)
            });
        }

        if (!response.ok) {
            throw new Error("Ошибка получения вакансий");
        }

        const data = await response.json();

        document.getElementById("results-title").textContent =
            "Найдено вакансий: " + data.total;

        statusText.textContent = data.total === 0
            ? "Подходящие вакансии не найдены"
            : "";

        data.items.forEach(showVacancyCard);

    } catch (error) {
        statusText.textContent = "Не удалось загрузить вакансии";
    }
}

// Отображение карточки вакансии
function showVacancyCard(vacancy) {
    const card = document.createElement("article");
    card.className = "vacancy-card";

    const title = document.createElement("h3");
    title.textContent = vacancy.title;

    const info = document.createElement("p");
    info.textContent = [
        vacancy.direction,
        vacancy.experience_level,
        vacancy.work_format,
        vacancy.employment_type
    ].join(" · ");

    const button = document.createElement("button");
    button.textContent = "Подробнее";
    button.addEventListener("click", () => {
        showDetails(vacancy.vacancy_id);
    });

    card.append(title, info, button);
    vacancyList.appendChild(card);
}

// Применение фильтров
form.addEventListener("submit", (event) => {
    event.preventDefault();

    const filters = {};

    const fields = [
        "search",
        "direction",
        "experience_level",
        "work_format",
        "employment_type"
    ];

    fields.forEach((field) => {
        const value = document.getElementById(field).value.trim();

        if (value !== "") {
            filters[field] = value;
        }
    });

    loadVacancies(filters);
});

// Сброс фильтров
form.addEventListener("reset", () => {
    loadVacancies();
});

// Просмотр отдельной вакансии
async function showDetails(id) {
    try {
        const response = await fetch(`/vacancies/${id}`);

        if (!response.ok) {
            throw new Error("Вакансия не найдена");
        }

        const vacancy = await response.json();
        const content = document.getElementById("details-content");

        content.replaceChildren();

        const title = document.createElement("h2");
        title.textContent = vacancy.title;

        const table = document.createElement("table");

        const rows = [
            ["Параметр", "Значение"],
            ["Направление", vacancy.direction],
            ["Опыт работы", vacancy.experience_level],
            ["Формат работы", vacancy.work_format],
            ["Тип занятости", vacancy.employment_type]
        ];

        rows.forEach((row, index) => {
            const tr = document.createElement("tr");

            row.forEach((value) => {
                const cell = document.createElement(
                    index === 0 ? "th" : "td"
                );
                cell.textContent = value;
                tr.appendChild(cell);
            });

            table.appendChild(tr);
        });

        content.append(title, table);

        catalog.hidden = true;
        details.hidden = false;

    } catch (error) {
        statusText.textContent = "Не удалось открыть вакансию";
    }
}

// Возврат к каталогу
document.getElementById("back-button").addEventListener("click", () => {
    details.hidden = true;
    catalog.hidden = false;
});

// Загрузка каталога при открытии страницы
loadVacancies();
