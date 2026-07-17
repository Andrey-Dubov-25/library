EMAIL_LEN: int = 254
USERNAME_LEN: int = 150
PASSWORD_LEN: int = 256
LIBRARY_NAME_LEN: int = 128
LIBRARY_SLUG_LEN: int = 15
LIBRARY_FULLNESS_DEFAULT: int = 0
BOOK_TITLE_LEN: int = 128
ISBN_LEN: int = 256
AVAILABILITY_QUANTITY_DEFAULT: int = 0

# минимальное количество книг, чтобы стать донором
MIN_EXCESS_FOR_SENDER: int = 20

# минимум книг для перевозки
MOVE_AMOUNT_MIN: int = 10

# минимум свободного места у получателя
MIN_FREE_SPACE_FOR_ACCEPT: int = 5

# максимум свободного места у донора
MAX_FREE_SPACE_TO_SKIP: int = 10

# максимум книг у получателя 
MAX_QUANTITY_FOR_RECEIVER: int = 10

# максимум книг, чтобы считать библиотеку середняком
MAX_QUANTITY_FOR_MIDDLE_ZONE: int = 30
