from datetime import datetime

from aiogoogle import Aiogoogle

from app.services.utils import (
    SPREADSHEET_DEFAULT,
    PERMISSIONS_DEFAULT
)

FORMAT = "%Y/%m/%d %H:%M:%S"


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
    spreadsheetid = response['spreadsheetId']
    return spreadsheetid


async def set_user_permissions(
        spreadsheetid: str,
        wrapper_services: Aiogoogle
) -> None:
    """
    Устанавливает права доступа к таблице по её ID.

    spreadsheetid: ID таблицы, к которой нужно выдать доступ.
    wrapper_services: Объект Aiogoogle для работы с API Google.
    """
    permissions_body = PERMISSIONS_DEFAULT.deepcopy()
    service = await wrapper_services.discover('drive', 'v3')
    await wrapper_services.as_service_account(
        service.permissions.create(
            fileId=spreadsheetid,
            json=permissions_body,
            fields="id"
        ))


async def spreadsheets_update_value(
        spreadsheetid: str,
        сharity_projects: list,
        wrapper_services: Aiogoogle
) -> None:
    """
    Обновляет значения в Google Spreadsheet, добавляя информацию о проектах.

    spreadsheetid: ID таблицы, в которую будут внесены данные.
    сharity_projects: Список объектов проектов, содержащих поля name,
                             create_date, close_date и description.
    wrapper_services: Объект Aiogoogle для взаимодействия с API.
    """
    now_date_time = datetime.now().strftime(FORMAT)
    service = await wrapper_services.discover('sheets', 'v4')
    table_values = [
        ['Отчёт от', now_date_time],
        ['Топ проектов по скорости закрытия'],
        ['Название проекта', 'Время сбора', 'Описание']
    ]
    # Здесь в таблицу добавляются строчки
    for prj in сharity_projects:
        new_row = [
            prj.name,
            str(prj.close_date - prj.create_date),
            prj.description]
        table_values.append(new_row)

    update_body = {
        'majorDimension': 'ROWS',
        'values': table_values
    }
    await wrapper_services.as_service_account(
        service.spreadsheets.values.update(
            spreadsheetId=spreadsheetid,
            range='A1:E30',
            valueInputOption='USER_ENTERED',
            json=update_body
        )
    )
