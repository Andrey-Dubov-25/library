from django.db import models

from core import constants


class Library(models.Model):
    """Модель библиотеки."""

    name = models.CharField(
        max_length=constants.LIBRARY_NAME_LEN,
        unique=True,
        verbose_name='Библиотека',
        help_text='Название библиотеки'
    )
    slug = models.SlugField(
        max_length=constants.LIBRARY_SLUG_LEN,
        unique=True,
        verbose_name='Слаг',
        help_text='Отображение в ссылке на сайте'
    )
    capacity = models.PositiveIntegerField(
        verbose_name='Вместимость',
        help_text='Максимальное число книг в библиотеке'
    )
    fullness = models.PositiveIntegerField(
        default=constants.LIBRARY_FULLNESS_DEFAULT,
        verbose_name='Заполненность',
        help_text='Текущее количество книг в библиотеке'
    )

    class Meta:
        verbose_name = 'библиотека'
        verbose_name_plural = 'Библиотеки'

    def __str__(self):
        """Возвращает строковое представление."""
        return self.name


class Book(models.Model):
    """Модель книги."""

    title = models.CharField(
        max_length=constants.BOOK_TITLE_LEN,
        verbose_name='Название',
        help_text='Название книги'
    )
    isbn = models.CharField(
        max_length=constants.ISBN_LEN,
        unique=True,
        verbose_name='Код книги',
        help_text='Уникальный код книги'
    )

    class Meta:
        verbose_name = 'книга'
        verbose_name_plural = 'Книги'

    def __str__(self):
        """Возвращает строковое представление."""
        return self.title


class Stock(models.Model):
    """Модель наличия книги в библиотеке."""

    library = models.ForeignKey(
        Library,
        related_name='stocks',
        on_delete=models.CASCADE,
        verbose_name='Библиотека',
        help_text='Где хранится книга'
    )
    book = models.ForeignKey(
        Book,
        related_name='stocks',
        on_delete=models.CASCADE,
        verbose_name='Книга',
        help_text='Какая хранится книга'
    )
    quantity = models.PositiveSmallIntegerField(
        default=constants.AVAILABILITY_QUANTITY_DEFAULT,
        verbose_name='Количество',
        help_text='Количество книги в библиотеке'
    )

    class Meta:
        verbose_name = 'книга в библиотеке'
        verbose_name_plural = 'Книги в библиотеке'
        constraints = [
            models.UniqueConstraint(
                fields=('library', 'book'),
                name='unique_library_book_stock'
            )
        ]

    def __str__(self):
        """Возвращает строковое представление."""
        return f'{self.book} в {self.library}: {self.quantity}'
