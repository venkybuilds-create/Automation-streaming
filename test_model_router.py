import unittest
from model_router import select
class RouterTest(unittest.TestCase):
    def test_selection(self):
        a=dict(id="a",free_verified=True,connected=True,available=True,agents=["script"])
        b=dict(a,id="b")
        self.assertEqual(select([a,b],"script"),"a")
        self.assertEqual(select([a,b],"script","b"),"b")
        self.assertEqual(select([dict(a,available=False),b],"script"),"b")
        with self.assertRaises(RuntimeError):
            select([dict(a,free_verified=False)],"script")
        with self.assertRaises(RuntimeError):
            select([a],"script","b")
if __name__ == "__main__":
    unittest.main()
