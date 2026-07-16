from django.db import transaction


from books.models import Library, Stock
from collections import defaultdict

from . import constants


def build_rebalance_plan(
        stocks: list[Stock],
        libraries: list[Library],
        min_excess: int = constants.MIN_EXCESS_FOR_SENDER,
        move_amount: int = constants.MOVE_AMOUNT_MIN,
        min_free_space_for_accept: int = constants.MIN_FREE_SPACE_FOR_ACCEPT,
        max_quantity_for_receiver: int = constants.MAX_QUANTITY_FOR_RECEIVER,
        max_free_space_to_skip: int = constants.MAX_FREE_SPACE_TO_SKIP,
        max_quantity_for_middle_zone: int = (
            constants.MAX_QUANTITY_FOR_MIDDLE_ZONE
        )
) -> list[dict]:
    """
    Создает план перераспределения книг между библиотеками.

    Алгоритм проходит по каждой книге и пытается выровнять остатки:
    - Находит библиотеки-«доноры»: у них книг больше порога min_excess.
    - Ищет библиотеки-«получатели»: у них есть свободное место и они не
    переполнены.
    - Предлагает перевезти фиксированный объём move_amount.

    Параметры:
        stocks (list[Stock]): остатки книг по библиотекам (объекты Stock).
        libraries (list[Library]): список всех библиотек.

        min_excess (int): минимальное количество книг, при котором библиотека
        считается «донором». Если книг меньше — не трогаем.

        move_amount (int): минимальный размер одной перевозки.

        min_free_space_for_accept (int): сколько свободного места должно быть
        у библиотеки-получателя, чтобы рассматривать её как получателя.

        max_quantity_for_receiver (int): лимит на количество книг у получателя.

        max_free_space_to_skip (int): максимум свободного места у донора.

        max_quantity_for_middle_zone (int): порог «середины». Если у библиотеки
        книг меньше  — считаем её средней и не трогаем как донора.

    Возвращает:
        list[dict]:
            {
                "book": <объект Book>,
                "from_library": <объект Library (отправитель)>,
                "to_library": <объект Library (получатель)>,
                "amount": <int (сколько перевезти)>
            }
    """
    plan = []

    # Группируем остатки по книгам
    book_stocks = defaultdict(list)

    for stock in stocks:
        result = {
            'library': stock.library,
            'quantity': stock.quantity
        }
        book_stocks[stock.book].append(result)

    # Считаем свободное место по библиотекам
    library_free_space = {
        library: library.capacity - library.fullness for library in libraries
    }

    for book, entries in book_stocks.items():
        # Сортируем библиотеки по количеству книг (убывание)
        entries_sorted = sorted(
            entries,
            key=lambda x: x['quantity'],
            reverse=True
        )

        # Словарь для быстрого доступа к текущему количеству по библиотеке
        quantity_library = {
            entry['library']: entry['quantity'] for entry in entries_sorted
        }

        for entry in entries_sorted:
            library = entry['library']
            quantity = quantity_library[library]

            # Правило: минимальный избыток, чтобы быть отправителем
            if quantity < min_excess:
                continue

            free_here = library_free_space.get(library, 0)

            # Эвристика: не трогаем «средние» библиотеки
            if (
                free_here > max_free_space_to_skip
                and quantity < max_quantity_for_middle_zone
            ):
                continue

            # Ищем подходящего получателя
            for candidate in entries_sorted:
                target_library = candidate['library']

                if target_library == library:
                    continue

                target_quantity = quantity_library[target_library]

                target_free = library_free_space.get(target_library, 0)

                # Правило: минимум свободного места у получателя
                if (
                    target_free < min_free_space_for_accept
                    or target_free < move_amount
                    or target_quantity > max_quantity_for_receiver
                ):
                    continue

                can_move = min(move_amount, quantity, target_free)

                if can_move > 0:

                    result = {
                        'book': book,
                        'from_library': library,
                        'to_library': target_library,
                        'amount': can_move,
                        'reason': (
                            f"Избыток у отправителя: {quantity} шт., "
                            f"свободное место у получателя: {target_free} шт."
                        ),
                    }

                    plan.append(result)

                    quantity_library[library] -= can_move
                    quantity_library[target_library] += can_move

    return plan


@transaction.atomic
def apply_rebalance_plan(plan: list[dict]) -> None:
    """
    Применяет план перераспределения к базе данных в рамках одной транзакции.

    Для каждого действия из плана:
      - Уменьшает quantity у Stock отправителя.
      - Увеличивает quantity у Stock получателя (создаёт запись, если её не
      было).
      - Корректирует fullness у обеих библиотек.

    Параметр:
        plan (list[dict]): список действий, полученный от build_rebalance_plan.
        Каждый элемент — это:
            {
                "book": <Book>,
                "from_library": <Library>,
                "to_library": <Library>,
                "amount": <int>
            }

    Действия:
        - Обновляет таблицы Stock и Library.
        - Гарантирует целостность: либо применяются все изменения, либо ни одно
        (@transaction.atomic).
    """
    stocks_to_update = []
    stocks_to_create = []
    libraries_to_update = {}

    for action in plan:
        book = action['book']
        from_library = action['from_library']
        to_library = action['to_library']
        amount = action['amount']

        stock_from = Stock.objects.get(library=from_library, book=book)
        stock_from.quantity -= amount
        stocks_to_update.append(stock_from)

        stock_to, created = Stock.objects.get_or_create(
            library=to_library, book=book
        )
        stock_to.quantity += amount

        (stocks_to_create if created else stocks_to_update).append(stock_to)

        libraries_to_update.setdefault(
            from_library.id, from_library
        ).fullness -= amount
        libraries_to_update.setdefault(
            to_library.id, to_library
        ).fullness += amount

    if stocks_to_create:
        Stock.objects.bulk_create(stocks_to_create)

    if stocks_to_update:
        Stock.objects.bulk_update(stocks_to_update, ['quantity'])

    if libraries_to_update:
        Library.objects.bulk_update(libraries_to_update.values(), ['fullness'])
