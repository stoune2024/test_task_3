from fastapi import APIRouter, Query, Path
from .db import SessionDep, Wallets
from tronpy import Tron
from tronpy.exceptions import BadAddress, AddressNotFound
from typing import Annotated
from fastapi import Depends
from requests.exceptions import ReadTimeout, ConnectionError
from sqlmodel import select


def get_tron_connection():
    client = Tron(network='nile')
    return client


TronDep = Annotated[Tron, Depends(get_tron_connection)]


router = APIRouter(tags=['Взаимодействие с троном'])


@router.post('/{wallet_address}')
async def get_tron_info(
        wallet_address: str,
        session: SessionDep,
        tron_client: TronDep
):
    """
    Эндпоинт получения информации по адресу в сети трон.
    :param wallet_address: Адрес кошелька
    :param session: Сессия для взаимодействия с БД
    :param tron_client: Обьект для соединения с сетью трон
    :return: Информация об аккаунте
    """
    try:
        bandwidth = tron_client.get_bandwidth(wallet_address)
        trx_balance = tron_client.get_account_balance(wallet_address)
        session.add(Wallets(wallet_address=wallet_address))
        session.commit()
        return {
            'bandwidth': bandwidth,
            'trx': trx_balance
        }
    except BadAddress:
        return {
            'message': 'Адрес кошелька указан неправильно'
        }
    except AddressNotFound:
        return {
            'message': 'Кошелек с указанным адресом не существует'
        }
    except ReadTimeout:
        return {
            'message': 'Время ожидания ответа от сервера превысило ожидаемое'
        }
    except ConnectionError:
        return {
            'message': 'Ошибка подключения к серверву'
        }


@router.get("/wallets", response_model=list[Wallets])
def read_records(
        session: SessionDep,
        offset: Annotated[
            int,
            Query(
                title='Отступ для списка записей',
                ge=0,
                le=1000,
            )
        ] = 0,
        limit: Annotated[
            int,
            Query(
                title='Ограначитель списка записей',
                ge=0,
                le=1000
            )
        ] = 10,
):
    """
    Эндпоинт получения списка записей.
    :param session: Объект типа Session (сессия) для взаимодействия с БД
    :param offset: Отступ для списка записей (условно их максимум 1000). Используется для пагинации
    :param limit: Ограничитель максимального количества отображаемых записей. Используется для пагинации.
    :return: Список записей
    """
    records = session.exec(select(Wallets).offset(offset).limit(limit)).all()
    return records
