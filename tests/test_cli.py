"""
Persona Evolver - CLI 工具测试
"""

import unittest
import sys
import os
import io
from contextlib import redirect_stdout, redirect_stderr

# 添加父目录到路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from persona_cli import (
    show_traits, show_radar, show_history, set_trait,
    TRAIT_LABELS, TRAIT_EMOJI
)
from persona_core import PersonaCore


class TestCLIFunctions(unittest.TestCase):
    """CLI 函数单元测试"""

    def setUp(self):
        """初始化测试用 PersonaCore"""
        self.test_path = "./test_cli_data"
        self.persona = PersonaCore("test_cli_agent", data_dir=self.test_path)
        self.persona.load()

    def tearDown(self):
        """清理测试数据"""
        import shutil
        if os.path.exists(self.test_path):
            shutil.rmtree(self.test_path)

    def test_show_traits_output(self):
        """测试 show_traits 输出"""
        captured = io.StringIO()
        with redirect_stdout(captured):
            show_traits(self.persona)
        
        output = captured.getvalue()
        
        # 检查输出包含必要内容
        self.assertIn("人格特质", output)
        self.assertIn("热情值", output)
        self.assertIn("幽默值", output)
        self.assertIn("互动次数", output)
        # 检查进度条格式 [████░░░░]
        self.assertIn("[", output)
        self.assertIn("]", output)

    def test_show_radar_output(self):
        """测试 show_radar 输出"""
        captured = io.StringIO()
        with redirect_stdout(captured):
            show_radar(self.persona)
        
        output = captured.getvalue()
        
        # 检查输出包含必要内容
        self.assertIn("雷达图", output)
        self.assertIn("热情", output)
        self.assertIn("幽默", output)

    def test_show_history_empty(self):
        """测试空历史输出"""
        captured = io.StringIO()
        with redirect_stdout(captured):
            show_history(self.persona, limit=10)
        
        output = captured.getvalue()
        self.assertIn("历史记录", output)
        self.assertIn("(暂无历史记录)", output)

    def test_show_history_with_data(self):
        """测试有数据时的历史输出"""
        # 先设置一个系数，产生历史记录
        self.persona.set_trait("humor", 80, reason="test")
        self.persona.save()
        
        captured = io.StringIO()
        with redirect_stdout(captured):
            show_history(self.persona, limit=10)
        
        output = captured.getvalue()
        self.assertIn("幽默值", output)
        self.assertIn("→", output)

    def test_set_trait_valid(self):
        """测试设置有效系数"""
        result = set_trait(self.persona, "humor", 80)
        
        self.assertTrue(result)
        self.assertEqual(self.persona.get_traits()["humor"], 80)

    def test_set_trait_invalid_trait(self):
        """测试设置无效系数"""
        captured = io.StringIO()
        with redirect_stdout(captured):
            result = set_trait(self.persona, "invalid_trait", 50)
        
        output = captured.getvalue()
        
        self.assertFalse(result)
        self.assertIn("错误", output)
        self.assertIn("未知的系数", output)

    def test_set_trait_boundary_low(self):
        """测试设置系数边界值（低）"""
        result = set_trait(self.persona, "humor", 0)
        self.assertTrue(result)
        self.assertEqual(self.persona.get_traits()["humor"], 0)

    def test_set_trait_boundary_high(self):
        """测试设置系数边界值（高）"""
        result = set_trait(self.persona, "humor", 100)
        self.assertTrue(result)
        self.assertEqual(self.persona.get_traits()["humor"], 100)

    def test_set_trait_overflow_positive(self):
        """测试设置系数超出上限（应被截断）"""
        result = set_trait(self.persona, "humor", 150)
        self.assertTrue(result)
        # 系数应被截断到 100
        self.assertEqual(self.persona.get_traits()["humor"], 100)

    def test_set_trait_overflow_negative(self):
        """测试设置系数超出下限（应被截断）"""
        result = set_trait(self.persona, "humor", -50)
        self.assertTrue(result)
        # 系数应被截断到 0
        self.assertEqual(self.persona.get_traits()["humor"], 0)

    def test_all_traits_exist(self):
        """测试所有定义的系数都存在"""
        expected_traits = {
            "enthusiasm", "introversion", "temper",
            "rationality", "humor", "mystery"
        }
        self.assertEqual(set(TRAIT_LABELS.keys()), expected_traits)
        self.assertEqual(set(TRAIT_EMOJI.keys()), expected_traits)


class TestCLIHelp(unittest.TestCase):
    """CLI 帮助信息测试"""

    def test_cli_help_message(self):
        """测试 CLI 帮助信息"""
        import subprocess
        result = subprocess.run(
            ["python3", "persona_cli.py", "--help"],
            capture_output=True,
            text=True,
            cwd=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        )
        
        self.assertEqual(result.returncode, 0)
        self.assertIn("Persona Evolver", result.stdout)
        self.assertIn("show", result.stdout)
        self.assertIn("radar", result.stdout)
        self.assertIn("history", result.stdout)
        self.assertIn("set", result.stdout)


if __name__ == "__main__":
    unittest.main()
