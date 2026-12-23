import unittest
import copy
from decimal import Decimal
from fifo_lots import analyze

class TestAudit(unittest.TestCase):
    def txn(self,ident,side,q,p,fee=0,day="2026-01-01",asset="A"):
        return dict(id=ident,side=side,quantity=q,price=p,fee=fee,date=day,asset=asset)
    def runit(self,*tx):return analyze({"transactions":tx})
    def test_fifo(self):
        a=self.runit(self.txn("b1","buy",10,100),self.txn("b2","buy",5,120),self.txn("s","sell",12,130))
        self.assertEqual([x["quantity"] for x in a["realized"]],[10,2]);self.assertEqual(a["total_realized_gain"],320)
        self.assertEqual(a["open_lots"][0]["basis"],360)
    def test_partial_fee(self):
        a=self.runit(self.txn("b","buy",10,10,5),self.txn("s","sell",5,20,2))
        self.assertEqual(a["realized"][0]["basis"],Decimal("52.5"));self.assertEqual(a["realized"][0]["net_proceeds"],98)
    def test_fractional_residual(self):
        a=self.runit(self.txn("b","buy",3,0,1),self.txn("s1","sell",1,2),self.txn("s2","sell",2,2))
        self.assertEqual(sum(x["basis"] for x in a["realized"]),1);self.assertEqual(a["open_lots"],[])
    def test_short(self):
        with self.assertRaises(ValueError):self.runit(self.txn("s","sell",1,1))
    def test_duplicate(self):
        with self.assertRaises(ValueError):self.runit(self.txn("b","buy",1,1),self.txn("b","buy",1,1))
    def test_reverse(self):
        with self.assertRaises(ValueError):self.runit(self.txn("b","buy",1,1,day="2026-02-01"),self.txn("s","sell",1,2))
    def test_separate_assets(self):
        with self.assertRaises(ValueError):self.runit(self.txn("b","buy",1,1,asset="A"),self.txn("s","sell",1,2,asset="B"))

if __name__ == "__main__":
    unittest.main()
