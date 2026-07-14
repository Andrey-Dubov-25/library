from django.contrib import admin

from .models import Book, Library, Stock


@admin.register(Library)
class LibraryAdmin(admin.ModelAdmin):
    """Модель библиотеки в админке."""

    list_display = ('name', 'slug', 'capacity', 'fullness')
    list_filter = ('capacity',)
    search_fields = ('name', 'slug')
    ordering = ('name',)


@admin.register(Book)
class BookAdmin(admin.ModelAdmin):
    """Модель книги в админке."""

    list_display = ('title', 'isbn')
    list_filter = ('title',)
    search_fields = ('title', 'isbn')
    ordering = ('title',)


@admin.register(Stock)
class StockAdmin(admin.ModelAdmin):
    """Модель остатка книги бибилиотеке в админке."""

    list_display = ('library', 'book', 'quantity')
    list_filter = ('library', 'book')
    search_fields = ('library__name', 'book__title')
    ordering = ('library__name', 'book__title')
