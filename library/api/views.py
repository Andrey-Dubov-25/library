from rest_framework import viewsets, status
from rest_framework.views import APIView
from rest_framework.response import Response

from books.models import Book, Library, Stock
from core.views import build_rebalance_plan, apply_rebalance_plan
from .serializers import (
    BookSerializer, LibrarySerializer, StockSerializer, RebalanceSerializer
)


class BookViewSet(viewsets.ModelViewSet):
    """CRUD для книг."""
    queryset = Book.objects.all()
    serializer_class = BookSerializer


class LibraryViewSet(viewsets.ModelViewSet):
    """CRUD для библиотек."""
    queryset = Library.objects.all()
    serializer_class = LibrarySerializer


class StockViewSet(viewsets.ModelViewSet):
    """CRUD остатков книг в библиотеках."""
    serializer_class = StockSerializer

    def get_queryset(self):
        """Возвращает остатки с загруженными связанными объектами."""
        return Stock.objects.select_related('library', 'book')


class RebalanceView(APIView):
    """Перераспределения книг между библиотеками."""

    @staticmethod
    def get_plan():
        stocks = list(Stock.objects.select_related('library', 'book'))
        libraries = list(Library.objects.all())
        return build_rebalance_plan(stocks, libraries)

    def get(self, request):
        """Возвращает план перераспределения."""

        plan = self.get_plan()

        if not plan:
            return Response(
                {'message': 'План пуст - нечего перераспределять'},
                status=status.HTTP_200_OK
            )

        serializer = RebalanceSerializer(plan, many=True)

        return Response({'plan': serializer.data}, status=status.HTTP_200_OK)

    def post(self, request):
        """Применяет план базе данных."""

        plan = self.get_plan()

        if not plan:
            return Response(
                {'message': 'План пуст - нечего перераспределять'},
                status=status.HTTP_200_OK
            )

        apply_rebalance_plan(plan)

        return Response(
            {'message': 'План успешно применён'},
            status=status.HTTP_200_OK
        )
