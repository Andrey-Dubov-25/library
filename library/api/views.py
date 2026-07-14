from rest_framework import viewsets

from books.models import Library, Stock
from .serializers import LibrarySerializer, StockSerializer


class LibraryViewSet(viewsets.ModelViewSet):
    queryset = Library.objects.all()
    serializer_class = LibrarySerializer


class StockViewSet(viewsets.ModelViewSet):
    serializer_class = StockSerializer

    def get_queryset(self):
        return Stock.objects.select_related('library', 'book')