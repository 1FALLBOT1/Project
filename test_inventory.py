import os
import tempfile
import unittest
from inventory_module import (
    DuplicateProductError,
    InventoryManager,
    Product,
    ProductNotFoundError,
)


class TestInventoryModule(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.NamedTemporaryFile(delete=False, suffix=".json")
        self.tmp.close()
        self.manager = InventoryManager(storage_file=self.tmp.name)
        self.p1 = Product("A001", "Ноутбук", "Электроника", 60000.0, 3)
        self.p2 = Product("A002", "Мышь", "Электроника", 1500.0, 20)
        self.p3 = Product("B001", "Стол", "Мебель", 12000.0, 4)

    def tearDown(self):
        if os.path.exists(self.tmp.name):
            os.remove(self.tmp.name)

    def test_01_create_and_get_product(self):
        self.manager.add_product(self.p1)
        fetched = self.manager.get_product("A001")
        self.assertEqual(fetched.name, "Ноутбук")
        self.assertEqual(fetched.total_value(), 180000.0)

    def test_02_duplicate_sku_raises_error(self):
        self.manager.add_product(self.p1)
        with self.assertRaises(DuplicateProductError):
            self.manager.add_product(Product("A001", "Дубликат", "Электроника", 100.0, 1))

    def test_03_invalid_product_validation(self):
        with self.assertRaises(ValueError):
            Product("", "Без артикула", "Тест", 100.0, 1)
        with self.assertRaises(ValueError):
            Product("X1", "Минус цена", "Тест", -50.0, 1)
        with self.assertRaises(ValueError):
            Product("X2", "Минус остаток", "Тест", 50.0, -2)

    def test_04_get_nonexistent_product_raises_error(self):
        with self.assertRaises(ProductNotFoundError):
            self.manager.get_product("UNKNOWN")

    def test_05_list_and_filter_by_category(self):
        self.manager.add_product(self.p1)
        self.manager.add_product(self.p2)
        self.manager.add_product(self.p3)
        self.assertEqual(len(self.manager.list_products()), 3)
        electronics = self.manager.list_products(category="электроника")
        self.assertEqual(len(electronics), 2)

    def test_06_update_product(self):
        self.manager.add_product(self.p1)
        updated = self.manager.update_product("A001", price=55000.0, quantity=5)
        self.assertEqual(updated.price, 55000.0)
        self.assertEqual(updated.quantity, 5)

    def test_07_delete_product(self):
        self.manager.add_product(self.p1)
        self.manager.delete_product("A001")
        self.assertEqual(len(self.manager.list_products()), 0)
        with self.assertRaises(ProductNotFoundError):
            self.manager.delete_product("A001")

    def test_08_save_and_load_json(self):
        self.manager.add_product(self.p1)
        self.manager.add_product(self.p3)
        self.manager.save_to_file()

        new_manager = InventoryManager(storage_file=self.tmp.name)
        new_manager.load_from_file()
        self.assertEqual(len(new_manager.list_products()), 2)
        self.assertEqual(new_manager.get_product("B001").name, "Стол")

    def test_09_load_missing_file_raises_error(self):
        broken_manager = InventoryManager(storage_file="non_existent_file_12345.json")
        with self.assertRaises(FileNotFoundError):
            broken_manager.load_from_file()

    def test_10_report_total_value(self):
        self.manager.add_product(self.p1)
        self.manager.add_product(self.p2)
        self.assertEqual(self.manager.report_total_value(), 210000.0)

    def test_11_report_by_category(self):
        self.manager.add_product(self.p1)
        self.manager.add_product(self.p2)
        self.manager.add_product(self.p3)
        rep = self.manager.report_by_category()
        self.assertEqual(rep["Электроника"], 210000.0)
        self.assertEqual(rep["Мебель"], 48000.0)

    def test_12_report_low_stock(self):
        self.manager.add_product(self.p1)
        self.manager.add_product(self.p2)
        self.manager.add_product(self.p3)
        low = self.manager.report_low_stock(threshold=4)
        skus = [p.sku for p in low]
        self.assertEqual(skus, ["A001", "B001"])


if __name__ == "__main__":
    unittest.main()
