import json
from dataclasses import dataclass, asdict


class InventoryError(Exception):
    pass


class ProductNotFoundError(InventoryError):
    pass


class DuplicateProductError(InventoryError):
    pass


@dataclass
class Product:
    sku: str
    name: str
    category: str
    price: float
    quantity: int

    def __post_init__(self):
        self.sku = str(self.sku).strip()
        self.name = str(self.name).strip()
        self.category = str(self.category).strip()
        if not self.sku or not self.name or not self.category:
            raise ValueError("Артикул, название и категория не могут быть пустыми.")
        self.price = float(self.price)
        self.quantity = int(self.quantity)
        if self.price < 0:
            raise ValueError("Цена не может быть отрицательной.")
        if self.quantity < 0:
            raise ValueError("Количество не может быть отрицательным.")

    def total_value(self):
        return round(self.price * self.quantity, 2)


class InventoryManager:
    def __init__(self, storage_file="inventory.json"):
        self.storage_file = storage_file
        self._items = {}

    def add_product(self, product):
        if not isinstance(product, Product):
            raise TypeError("Ожидается объект Product.")
        if product.sku in self._items:
            raise DuplicateProductError(f"Товар с артикулом '{product.sku}' уже существует.")
        self._items[product.sku] = product

    def get_product(self, sku):
        sku = str(sku).strip()
        if sku not in self._items:
            raise ProductNotFoundError(f"Товар с артикулом '{sku}' не найден.")
        return self._items[sku]

    def list_products(self, category=None):
        items = list(self._items.values())
        if category:
            cat_lower = category.strip().lower()
            items = [p for p in items if p.category.lower() == cat_lower]
        return items

    def update_product(self, sku, name=None, category=None, price=None, quantity=None):
        product = self.get_product(sku)
        new_name = product.name if name is None else name
        new_cat = product.category if category is None else category
        new_price = product.price if price is None else price
        new_qty = product.quantity if quantity is None else quantity
        updated = Product(product.sku, new_name, new_cat, new_price, new_qty)
        self._items[product.sku] = updated
        return updated

    def delete_product(self, sku):
        sku = str(sku).strip()
        if sku not in self._items:
            raise ProductNotFoundError(f"Товар с артикулом '{sku}' не найден.")
        del self._items[sku]

    def save_to_file(self):
        data = [asdict(p) for p in self._items.values()]
        with open(self.storage_file, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=4)

    def load_from_file(self):
        with open(self.storage_file, "r", encoding="utf-8") as f:
            raw_list = json.load(f)
        self._items.clear()
        for entry in raw_list:
            p = Product(
                sku=entry["sku"],
                name=entry["name"],
                category=entry["category"],
                price=entry["price"],
                quantity=entry["quantity"],
            )
            self._items[p.sku] = p

    def report_total_value(self):
        return round(sum(p.total_value() for p in self._items.values()), 2)

    def report_by_category(self):
        summary = {}
        for p in self._items.values():
            summary[p.category] = round(summary.get(p.category, 0.0) + p.total_value(), 2)
        return summary

    def report_low_stock(self, threshold=5):
        if threshold < 0:
            raise ValueError("Порог остатка не может быть отрицательным.")
        return [p for p in self._items.values() if p.quantity <= threshold]


def main():
    manager = InventoryManager()
    line = "------------------------------------------------------"
    while True:
        print()
        print(line)
        print("Модуль учёта товаров (CRUD + JSON + Отчёты)")
        print("1. Добавить товар (Create)")
        print("2. Показать все товары (Read)")
        print("3. Обновить товар (Update)")
        print("4. Удалить товар (Delete)")
        print("5. Сохранить склад в файл")
        print("6. Загрузить склад из файла")
        print("7. Отчёт: общая стоимость и по категориям")
        print("8. Отчёт: товары с низким остатком")
        print("0. Выход")
        print(line)

        choice = input("Выберите действие (0–8): ").strip()
        try:
            if choice == "1":
                sku = input("Артикул: ")
                name = input("Название: ")
                cat = input("Категория: ")
                price = float(input("Цена: "))
                qty = int(input("Количество: "))
                manager.add_product(Product(sku, name, cat, price, qty))
                print("Товар добавлен.")
            elif choice == "2":
                items = manager.list_products()
                if not items:
                    print("Склад пуст.")
                for p in items:
                    print(f" - [{p.sku}] {p.name} ({p.category}): {p.price:.2f} руб. x {p.quantity} = {p.total_value():.2f} руб.")
            elif choice == "3":
                sku = input("Артикул товара для обновления: ")
                price = float(input("Новая цена: "))
                qty = int(input("Новое количество: "))
                manager.update_product(sku, price=price, quantity=qty)
                print("Данные товара обновлены.")
            elif choice == "4":
                sku = input("Артикул товара для удаления: ")
                manager.delete_product(sku)
                print("Товар удалён.")
            elif choice == "5":
                manager.save_to_file()
                print(f"Сохранено в '{manager.storage_file}'.")
            elif choice == "6":
                manager.load_from_file()
                print(f"Загружено из '{manager.storage_file}'.")
            elif choice == "7":
                print(f"Общая стоимость склада: {manager.report_total_value():.2f} руб.")
                for cat, val in manager.report_by_category().items():
                    print(f" - Категория '{cat}': {val:.2f} руб.")
            elif choice == "8":
                thr = int(input("Порог остатка (например, 5): "))
                low = manager.report_low_stock(thr)
                if not low:
                    print("Товаров с критическим остатком нет.")
                for p in low:
                    print(f" - [{p.sku}] {p.name}: осталось {p.quantity} шт.")
            elif choice == "0":
                print("Выход из программы.")
                break
            else:
                print("Неизвестная команда.")
        except (InventoryError, ValueError, FileNotFoundError, json.JSONDecodeError) as e:
            print("Ошибка:", e)


if __name__ == "__main__":
    main()
