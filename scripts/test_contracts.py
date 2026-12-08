"""Offline checks of the request contract. Run from the project root."""
import unittest
from pydantic import ValidationError
from backend.schemas import Config, Order

class Contracts(unittest.TestCase):
    base=dict(request_id="demo",customer_id="CUST-1001",category="electronics",unit_price=1299,
              quantity=1,product_name="USB-C charger",region="Kolkata")
    def test_valid_categories(self):
        for c in ("electronics","clothing","grocery"):
            self.assertEqual(Order(**{**self.base,"category":c}).category,c)

    def test_invalid_inputs(self):
        for invalid in ({"category":"cars"},{"quantity":0},{"unit_price":"1.001"},{"customer_id":" "},
                        {"timestamp":"2026-12-06T10:00:00"},{"unexpected":1}):
            with self.subTest(invalid=invalid), self.assertRaises(ValidationError):
                Order(**{**self.base,**invalid})

    def test_generator_bounds(self):
        self.assertEqual(Config(weights=[80,10,10]).weights,[80,10,10])
        for invalid in ({"weights":[80,10,9]},{"weights":[101,0,-1]},{"rate":0},{"spike_seconds":301}):
            with self.subTest(invalid=invalid), self.assertRaises(ValidationError):
                Config(**invalid)
if __name__=="__main__":
    unittest.main()

