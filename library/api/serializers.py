from rest_framework import serializers

from books.models import Library, Book, Stock


class LibrarySerializer(serializers.ModelSerializer):
    class Meta:
        model = Library
        fields = ['id', 'name', 'slug', 'capacity', 'fullness']


class BookSerializer(serializers.ModelSerializer):
    class Meta:
        model = Book
        fields = ['id', 'title', 'isbn']


class StockSerializer(serializers.ModelSerializer):
    library_name = serializers.CharField(source='library.name', read_only=True)
    book_title = serializers.CharField(source='book.title', read_only=True)

    class Meta:
        model = Stock
        fields = [
            'id', 'library', 'book', 'quantity', 'library_name', 'book_title'
        ]

    def validate_quantity(self, value):
        if value < 0:
            raise serializers.ValidationError(
                'Количество не может быть отрицательным.'
            )
        return value
