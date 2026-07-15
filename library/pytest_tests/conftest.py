
import pytest
from books.models import Book, Library, Stock

@pytest.fixture
def book():
    """Создает одну книгу."""
    return Book.objects.create(title='Test Book', isbn='12345')


@pytest.fixture
def library_a():
    """Создает библиотеку A (полную)."""
    return Library.objects.create(
        name='Library A', slug='lib-a', capacity=100, fullness=80
    )


@pytest.fixture
def library_b():
    """Создает библиотеку B (полупустую)."""
    return Library.objects.create(
        name='Library B', slug='lib-b', capacity=100, fullness=20
    )


@pytest.fixture
def stock_a(book, library_a):
    """Создаем книги в библиотеке A."""

    return Stock.objects.create(library=library_a, book=book, quantity=50)


@pytest.fixture
def stock_b(book, library_b):
    """Создаем книги в библиотеке B."""

    return Stock.objects.create(library=library_b, book=book, quantity=10)


@pytest.fixture
def libraries(library_a, library_b):
    """Создаем список библиотек."""

    return [library_a, library_b]


@pytest.fixture
def stocks(stock_a, stock_b):
    """Создаем список книг в библиотеках."""

    return [stock_a, stock_b]