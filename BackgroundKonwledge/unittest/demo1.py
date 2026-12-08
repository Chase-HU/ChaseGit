import unittest
import io
from contextlib import redirect_stdout

out = io.StringIO()

# 用 with 语句 临时劫持输出 !!!!! 妙!!!!
with redirect_stdout(out):
    print("hello")

class TestDemo(unittest.TestCase):
    def test_addition(self):
        self.assertEqual(1+1, 2)
    
    def test_substirng(self):
        self.assertIn("ell", "hello")
        
unittest.main()