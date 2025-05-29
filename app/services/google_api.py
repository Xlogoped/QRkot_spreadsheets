from datetime import datetime

from aiogoogle import Aiogoogle

from app.services.utils import (
    SPREADSHEET_DEFAULT,
    PERMISSIONS_DEFAULT,
    FORMAT,
    TABLE_HEADER,
    UPDATE_RANGE,
    VALUE_INPUT_OPTION,
)


async def spreadsheets_create(wrapper_services: Aiogoogle) -> str:
    """
    Создаёт новый Google Spreadsheet с текущей датой и временем в названии.

    wrapper_services: Объект Aiogoogle, обёртка для работы с API Google.
    return: ID созданной таблицы (spreadsheetId)
    """
    now_date_time = datetime.now().strftime(FORMAT)
    title = f'Отчет от {now_date_time}'
    service = await wrapper_services.discover('sheets', 'v4')
    spreadsheet_body = SPREADSHEET_DEFAULT.deepcopy()
    spreadsheet_body['properties']['title'] = title

    response = await wrapper_services.as_service_account(
        service.spreadsheets.create(json=spreadsheet_body)
    )
    spreadsheet_id = response['spreadsheetId']
    return spreadsheet_id


async def set_user_permissions(
        spreadsheet_id: str,
        wrapper_services: Aiogoogle
) -> None:
    """
    Устанавливает права доступа к таблице по её ID.

    spreadsheet_id: ID таблицы, к которой нужно выдать доступ.
    wrapper_services: Объект Aiogoogle для работы с API Google.
    """
    permissions_body = PERMISSIONS_DEFAULT.deepcopy()
    service = await wrapper_services.discover('drive', 'v3')
    await wrapper_services.as_service_account(
        service.permissions.create(
            fileId=spreadsheet_id,
            json=permissions_body,
            fields="id"
        )
    )


async def spreadsheets_update_value(
        spreadsheet_id: str,
        charity_projects: list,
        wrapper_services: Aiogoogle
) -> None:
    """
    Обновляет значения в Google Spreadsheet, добавляя информацию о проектах.

    spreadsheet_id: ID таблицы, в которую будут внесены данные.
    charity_projects: Список объектов проектов, содержащих поля name,
                      create_date, close_date и description.
    wrapper_services: Объект Aiogoogle для взаимодействия с API.
    """
    now_date_time = datetime.now().strftime(FORMAT)
    service = await wrapper_services.discover('sheets', 'v4')

    table_values = TABLE_HEADER.copy()
    table_values[0][1] = now_date_time

    # Здесь в таблицу добавляются строчки
    for project in charity_projects:
        new_row = [
            project.name,
            str(project.close_date - project.create_date),
            project.description
        ]
        table_values.append(new_row)

    update_body = {
        'majorDimension': 'ROWS',
        'values': table_values
    }

    await wrapper_services.as_service_account(
        service.spreadsheets.values.update(
            spreadsheetId=spreadsheet_id,
            range=UPDATE_RANGE,
            valueInputOption=VALUE_INPUT_OPTION,
            json=update_body
        )
    )
