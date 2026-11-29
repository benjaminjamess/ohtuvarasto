import unittest

from app import create_app


class TestWarehouseApp(unittest.TestCase):
    def setUp(self):
        self.client = create_app().test_client()

    def test_create_and_list_warehouses(self):
        response = self.client.post(
            "/warehouses",
            data={"name": "Cold storage", "capacity": "20"},
        )
        self.client.post("/warehouses", data={"name": "Dry storage", "capacity": "5"})

        self.assertEqual(response.status_code, 303)
        page = self.client.get("/")
        self.assertIn(b"Cold storage", page.data)
        self.assertIn(b"Dry storage", page.data)
        self.assertIn(b"Balance: 0</p>", page.data)
        self.assertIn(b"Volume: 20.0", page.data)

    def test_add_and_take_stock(self):
        self.client.post("/warehouses", data={"name": "A", "capacity": "10"})

        add_response = self.client.post("/warehouses/1/add", data={"amount": "7"})
        take_response = self.client.post("/warehouses/1/take", data={"amount": "2"})

        self.assertEqual(add_response.status_code, 303)
        self.assertEqual(take_response.status_code, 303)
        self.assertIn(b"Balance: 5.0", self.client.get("/").data)

    def test_invalid_warehouse_and_amount_are_rejected(self):
        missing_warehouse = self.client.post("/warehouses/1/add", data={"amount": "1"})
        invalid_warehouse = self.client.post(
            "/warehouses",
            data={"name": "A", "capacity": "0"},
        )
        self.client.post("/warehouses", data={"name": "A", "capacity": "10"})
        invalid_amount = self.client.post("/warehouses/1/add", data={"amount": "-1"})

        self.assertEqual(missing_warehouse.status_code, 404)
        self.assertEqual(invalid_warehouse.status_code, 400)
        self.assertEqual(invalid_amount.status_code, 400)
