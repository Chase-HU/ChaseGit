import unittest 
import subprocess
from contextlib import redirect_stdout
from contextlib import redirect_stderr
import io 

from chasegit.cli import main

class TestCli(unittest.TestCase):
    def test_version_prints_exact_text_and_returns_zero(self):
        # 开一个进程
        res = subprocess.run(
            ["./chase", "--version"],
            capture_output=True,
            text=True,
        )
        # 测试退出码
        self.assertEqual(res.returncode, 0)
        # 测试版本输出
        self.assertEqual(res.stdout, "chase version 0.1.0\n")
        
    def test_version_prints_with_short_prarm_and_returns_zero(self):
        # 开一个进程
        res = subprocess.run(
            ["./chase", "-v"],
            capture_output = True,
            text = True,
        )
        
        # 测试退出码
        self.assertEqual(res.returncode, 0)
        # 测试版本输出
        self.assertEqual(res.stdout, "chase version 0.1.0\n")
    
    def test_no_args_prints_help_and_returns_zero(self):
        res = subprocess.run(
            ["./chase"],
            capture_output=True,
            text=True
        )
        # 测试退出码
        self.assertEqual(res.returncode, 0)
        # 测试输出
        self.assertIn("usage: chase", res.stdout)
    
    def test_unknown_command_reports_to_stderr_and_returns_two(self):
        nums_commads = ["0", "1", "2", "3", "4", "5", "6", "7","8","9"]
        part_letter_commands = ["a", "b", "c"]
        
        for num in nums_commads:
            for letter in part_letter_commands:
                systhesis_command = num+letter
                res = subprocess.run(
                    ["./chase", systhesis_command],
                    capture_output=True,
                    text=True,
                )
                self.assertEqual(res.returncode, 2)
                self.assertIn("chase: error: ", res.stderr)
    
    def test_main_entrance_version_prints_and_return_code_0(self):
        # 由于调用main函数输出结果默认打印到控制台上的stdout, 因此使用 contextlib 中的 redirct_stdout 拦截到 io.StringIo
        out = io.StringIO()
        with redirect_stdout(out):
            exit_code = main(["--version"])
        self.assertEqual(out.getvalue(), "chase version 0.1.0\n")
        self.assertEqual(exit_code, 0)
    
    def test_main_entrance_without_command(self):
        out = io.StringIO()
        with redirect_stdout(out):
            exit_code = main([])
        
        self.assertEqual(0, exit_code)
        self.assertIn("usage: chase", out.getvalue())
    
    def test_main_entrance_with_unknown_command(self):
        err_out = io.StringIO()
        with redirect_stderr(err_out):
            exit_code = main(["13124"])
        
        self.assertEqual(2, exit_code)
        self.assertIn("chase: error:", err_out.getvalue())
    
    
    
    
    

