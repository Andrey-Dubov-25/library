from rest_framework import serializers

from books.models import Library, Book, Stock


class LibrarySerializer(serializers.ModelSerializer):
    """Сериализатор для библиотеки."""
    class Meta:
        model = Library
        fields = ['id', 'name', 'slug', 'capacity', 'fullness']


class BookSerializer(serializers.ModelSerializer):
    """Сериализатор для книги."""
    class Meta:
        model = Book
        fields = ['id', 'title', 'isbn']


class StockSerializer(serializers.ModelSerializer):
    """Сериализатор для остатков книг в библиотеке."""
    library_name = serializers.CharField(source='library.name', read_only=True)
    book_title = serializers.CharField(source='book.title', read_only=True)

    class Meta:
        model = Stock
        fields = [
            'id', 'library', 'book', 'quantity', 'library_name', 'book_title'
        ]

    def validate_quantity(self, value):
        """Валидация поле quantity: только положительные значения."""

        if value < 0:
            raise serializers.ValidationError(
                'Количество не может быть отрицательным.'
            )

        return value


class RebalanceSerializer(serializers.Serializer):
    """
    Сериализует действие из плана перераспределения:
      - book — название книги
      - from_library — имя библиотеки-отправителя
      - to_library — имя библиотеки-получателя
      - amount — сколько книг нужно перевезти
      - reason — причины ребалансировки
    """
    book = serializers.CharField()
    from_library = serializers.CharField()
    to_library = serializers.CharField()
    amount = serializers.IntegerField()
    reason = serializers.CharField()
