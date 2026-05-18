# 1. РОДИТЕЛЬСКИЙ КЛАСС (БАЗОВЫЙ ТОВАР)
# =====================================================================
class Product:
    def __init__(self, name: str, price: float):
        self.name = name
        # Инициализируем приватный атрибут через сеттер, 
        # чтобы сразу сработала валидация цены
        self.__price = 0.0
        self.set_price(price)

    # Инкапсуляция: Сеттер для безопасного изменения цены
    def set_price(self, new_price: float) -> None:
        if new_price > 0:
            self.__price = new_price
        else:
            print("Ошибка безопасности: Цена должна быть положительной!")

    # Инкапсуляция: Геттер для получения цены
    def get_price(self) -> float:
        return self.__price

    # Базовый расчет стоимости
    def calculate_cost(self) -> float:
        return self.get_price()

    # Базовое отображение информации
    def get_display_info(self) -> str:
        return f"Товар: {self.name} | Цена: {self.get_price()} руб."


# =====================================================================
# 2. ДОЧЕРНИЙ КЛАСС (ВЕСОВОЙ ТОВАР)
# =====================================================================
class WeighableProduct(Product):
    def __init__(self, name: str, price: float, weight: float):
        # Наследование: вызываем конструктор родительского класса
        super().__init__(name, price)
        self.weight = weight

    # Полиморфизм: переопределение метода расчета стоимости (Цена * Вес)
    def calculate_cost(self) -> float:
        return self.get_price() * self.weight

    # Полиморфизм: переопределение метода вывода информации
    def get_display_info(self) -> str:
        return f"Весовой товар: {self.name} | Вес: {self.weight} кг | Итого: {self.calculate_cost()} руб."


# =====================================================================
# 3. ДОЧЕРНИЙ КЛАСС (ТОВАР В УПАКОВКЕ)
# =====================================================================
class PackagedProduct(Product):
    def __init__(self, name: str, price: float, quantity: int):
        # Наследование: вызываем конструктор родительского класса
        super().__init__(name, price)
        self.quantity = quantity

    # Полиморфизм: переопределение метода расчета стоимости (Цена * Количество)
    def calculate_cost(self) -> float:
        return self.get_price() * self.quantity

    # Полиморфизм: переопределение метода вывода информации
    def get_display_info(self) -> str:
        return f"Упаковка: {self.name} | Количество: {self.quantity} шт. | Итого: {self.calculate_cost()} руб."


# =====================================================================
# 4. СИМУЛЯЦИЯ РАБОТЫ КАССЫ
# =====================================================================
if __name__ == "__main__":
    # Создаем пустую корзину
    cart = []

    # Добавляем три объекта разных типов (Базовый, Весовой, Штучный)
    milk = Product("Молоко", 100)
    apples = WeighableProduct("Яблоки", 50, 2.5)
    eggs = PackagedProduct("Яйца", 12, 10)

    cart.append(milk)
    cart.append(apples)
    cart.append(eggs)

    # Попытка «взлома»: ввод отрицательной цены для молока
    milk.set_price(-200)
    print()  # Пустая строка для разделения вывода ошибки и чека

    # Формирование итогового чека (демонстрация Полиморфизма)
    print("--- Чек EcoMarket ---")
    total_sum = 0.0

    for item in cart:
        # Python автоматически определяет, какой именно метод вызвать
        print(item.get_display_info())
        total_sum += item.calculate_cost()

    print("---------------------")
    print(f"ИТОГО К ОПЛАТЕ: {total_sum} руб.")