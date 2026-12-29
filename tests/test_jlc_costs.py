import json
import unittest
from datetime import datetime, timezone, timedelta
from unittest.mock import patch

from electrical import jlc_costs as costs


class Pricing(unittest.TestCase):
    def setUp(self):
        self.part = dict(mpn="example", category="Extended", stock=20, minimum=0,
                         loss=0, status="checked", tiers={"1":"2.50", "10":"2.00"})
        self.bom = {"C123":["U3"]}

    def test_price_and_fee_math(self):
        small = costs.estimate(self.bom, {"C123":self.part}, 2, 34)
        self.assertEqual(small["parts"], "5.00")
        self.assertEqual(small["order"], ["19.89", "22.89"])
        large = costs.estimate(self.bom, {"C123":self.part}, 10, 34)
        self.assertEqual(large["parts"], "20.00")
        self.assertEqual(large["per_board"], ["3.53", "3.83"])

    def test_passives(self):
        part = dict(self.part, minimum=20, loss=6, category="Basic")
        bom = {"C123":["C7","C8"]}
        for qty, need, state in [(2,20,"In stock"),(5,20,"In stock"),(10,26,"Shortage")]:
            order = costs.estimate(bom, {"C123":part}, qty, 34)
            self.assertEqual(order["lines"]["C123"]["required"],need)
            self.assertEqual(order["status"],state)
            self.assertLess(float(order["assembly"]),11)

    def test_catalog_identity(self):
        row = dict(componentCode="C123",componentModelEn="example",assemblyMode="smtWeld",
                   overseasStockCount=0,componentLibraryType="base",leastPatchNumber=20,lossNumber=6)
        page = 'Economic and Standard "priceCurrency":"USD" "componentInfo":'+json.dumps(row)
        page += '"componentCode":"C123","startNumber":1,"endNumber":99,"productPrice":0.23,'
        result = costs.parse(page,"C123","example")
        costs.validate(result,"example")
        self.assertEqual(result["stock"],0)
        with self.assertRaises(ValueError):
            costs.parse(page,"C123","wrong")
        with self.assertRaises(ValueError):
            costs.validate(dict(result,tiers={}),"example")

    @patch.object(costs.time,"sleep")
    def test_cache_and_expiry(self, sleep):
        now = datetime.now(timezone.utc)
        for days,mpn,status in [(1,"example","cached"),(8,"example","unknown"),(0,"other","unknown")]:
            old = dict(self.part,mpn=mpn,checked=(now-timedelta(days=days)).isoformat())
            previous = json.dumps({"parts":{"C123":old}})
            with patch.object(costs,"fetch",side_effect=[OSError(),OSError(),previous]), patch("builtins.print"):
                parts = costs.lookup({"C123":"example"},now)
            self.assertEqual(parts["C123"]["status"],status)
            order = costs.estimate(self.bom,parts,5,34)
            self.assertEqual("order" in order,status=="cached")
