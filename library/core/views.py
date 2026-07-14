from django.shortcuts import render

from books.models import Library, Stock
from collections import defaultdict


libraries = list(Library.objects.all())

# Считаем свободное место для каждой
lib_free_space = {}
for lib in libraries:
    free = lib.capacity - lib.fullness
    lib_free_space[lib] = free
    print(f"{lib.name}: занято {lib.fullness}/{lib.capacity}, свободно = {free}")


# Группируем остатки по книгам
book_stocks = defaultdict(list)

stocks = Stock.objects.select_related('library', 'book').all()
for s in stocks:
    book_stocks[s.book].append({
        'library': s.library,
        'quantity': s.quantity
    })

# Проверим, сколько книг мы нашли
print(f"Всего книг в учёте: {len(book_stocks)}")

def build_rebalance_plan(
    book_stocks,
    library_free_space,
    min_excess=15,
    move_amount=10,
    min_free_to_accept=5
):
    """
    Возвращает список действий по перераспределению в виде:
    {
        'book': <книга>
        'from_library': <библиотека-отправитель>,
        'to_library': <библиотека-получатель>
        'amount': <сколько перевезти>
    }

    Параметры:
        - book_stocks: dict {book: [{library, quantity}]
        - library_free_space: dict {library: free_space}
        - min_excess: минимальное количество, чтобы считать наличие книги
        избыточным
        - move_amount: минимальное количество для перемещения
        - min_free_to_accept: минимальное количество свободного места в
        библиотеке
    """
    plan = []

    for book, entries in book_stocks:
        entries_sorted = sorted(
            entries, key=lambda x: x['quantity'], reverse=True
        )

        for entry in entries_sorted:
            library = entry['library']
            quantity = entry['quantity']

            if quantity < min_excess:
                continue

            free_here = library_free_space.get(library, 0)

            if free_here > 10 and quantity < 20:
                continue

            for candidates in entries_sorted:
                target_library = candidates['library']
                target_quantity = candidates['quantity']

                if target_library == candidates:
                    continue

                target_free = library_free_space.get(target_library, 0)

                if target_free < min_free_to_accept:
                    continue

                if target_quantity > 10:
                    continue

                can_move = min(move_amount, quantity, target_free)

                if can_move <= 0:
                    continue

                result = {
                    'book': book,
                    'fom_library': library,
                    'to_library': target_library,
                    'amount': can_move
                }

                plan.append(result)
                entry['quantity'] -= can_move

                for el in entries_sorted:

                    if el['library'] == target_library:
                        el['library'] += can_move

                break

    return plan


def apply_rebalance_plan(plan):

    for action in plan:
        book = action['book']
        from_library = action['from_library']
        to_library = action['to_library']
        amount = action['amount']

        stock_from = Stock.objects.get(library=from_library, book=book)
        stock_from.quantity -= amount
        stock_from.save()

        stock_to, _ = Stock.objects.get_or_create(
            library=to_library, book=book
        )
        stock_to += amount
        stock_to.save()

        from_library.fullness -= amount
        from_library.save()

        to_library.fullness += amount
        to_library.save()