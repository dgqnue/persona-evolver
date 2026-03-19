"""
Persona Evolver - 单元测试
"""

import unittest
import os
import shutil
from src.trait_manager import TraitManager, TraitHistory, VALID_TRAITS
from src.trait_adjuster import TraitAdjuster
from src.memory_handler import MemoryHandler
from src.persona_core import PersonaCore


class TestTraitManager(unittest.TestCase):
    """TraitManager 测试"""

    def setUp(self):
        self.tm = TraitManager()

    def test_default_traits(self):
        """测试默认系数都是50"""
        for trait in VALID_TRAITS:
            self.assertEqual(self.tm.get_trait(trait), 50)

    def test_set_and_get_trait(self):
        """测试设置和获取系数"""
        self.tm.set_trait("humor", 75)
        self.assertEqual(self.tm.get_trait("humor"), 75)

    def test_trait_boundary(self):
        """测试系数边界截断"""
        self.tm.set_trait("enthusiasm", 150)
        self.assertEqual(self.tm.get_trait("enthusiasm"), 100)
        
        self.tm.set_trait("enthusiasm", -50)
        self.assertEqual(self.tm.get_trait("enthusiasm"), 0)

    def test_invalid_trait(self):
        """测试无效 trait 抛出异常"""
        with self.assertRaises(ValueError):
            self.tm.get_trait("invalid_trait")

    def test_get_all_traits(self):
        """测试获取所有系数"""
        traits = self.tm.get_all_traits()
        self.assertEqual(len(traits), 6)
        self.assertIn("humor", traits)
        self.assertIn("enthusiasm", traits)

    def test_history_record(self):
        """测试历史记录"""
        self.tm.record_change("humor", 50, 55, "test", 0.8)
        history = self.tm.get_history()
        self.assertEqual(len(history), 1)
        self.assertEqual(history[0]["trait"], "humor")
        self.assertEqual(history[0]["old_value"], 50)
        self.assertEqual(history[0]["new_value"], 55)

    def test_interaction_count(self):
        """测试互动计数"""
        self.assertEqual(self.tm.interaction_count, 0)
        self.tm.increment_interaction()
        self.assertEqual(self.tm.interaction_count, 1)


class TestTraitAdjuster(unittest.TestCase):
    """TraitAdjuster 测试"""

    def test_should_adjust_below_threshold(self):
        """测试变化小于阈值时不调整"""
        self.assertFalse(TraitAdjuster.should_adjust(50, 53))
        self.assertFalse(TraitAdjuster.should_adjust(50, 47))

    def test_should_adjust_above_threshold(self):
        """测试变化大于等于阈值时调整"""
        self.assertTrue(TraitAdjuster.should_adjust(50, 56))
        self.assertTrue(TraitAdjuster.should_adjust(50, 44))

    def test_basic_adjustment(self):
        """测试基本调整"""
        # 从50调整到70，置信度1.0
        new_val = TraitAdjuster.adjust(50, 70, 1.0)
        # 50 + (70-50) * 0.1 = 52
        self.assertEqual(new_val, 52)

    def test_inertia_at_low_value(self):
        """测试低值惯性"""
        # 当前值20（低于30），应该更难调整
        new_val = TraitAdjuster.adjust(20, 60, 1.0)
        # 20 + (60-20) * 0.1 * 0.5 = 20 + 2 = 22
        self.assertEqual(new_val, 22)

    def test_inertia_at_high_value(self):
        """测试高值惯性"""
        # 当前值80（高于70），应该更难调整
        new_val = TraitAdjuster.adjust(80, 30, 1.0)
        # 80 + (30-80) * 0.1 * 0.5 = 80 - 2.5 = 77.5 → 78
        self.assertEqual(new_val, 78)

    def test_confidence_effect(self):
        """测试置信度影响"""
        # 高置信度
        high = TraitAdjuster.adjust(50, 80, 1.0)
        # 低置信度
        low = TraitAdjuster.adjust(50, 80, 0.5)
        self.assertLess(low, high)

    def test_boundary(self):
        """测试边界截断"""
        # 98 → 100，差值 2 < 阈值 5，所以不调整
        new_val = TraitAdjuster.adjust(98, 100, 1.0)
        self.assertEqual(new_val, 98)  # 因为阈值保护，不调整
        
        # 2 → 0，差值 2 < 阈值 5，所以不调整  
        new_val = TraitAdjuster.adjust(2, 0, 1.0)
        self.assertEqual(new_val, 2)  # 因为阈值保护，不调整
        
        # 80 → 100，差值 20 >= 阈值，调整（但有惯性）
        new_val = TraitAdjuster.adjust(80, 100, 1.0)
        self.assertGreater(new_val, 80)
        self.assertLessEqual(new_val, 100)


class TestMemoryHandler(unittest.TestCase):
    """MemoryHandler 测试"""

    def setUp(self):
        self.test_path = "./test_data"
        self.handler = MemoryHandler(base_path=self.test_path)

    def tearDown(self):
        if os.path.exists(self.test_path):
            shutil.rmtree(self.test_path)

    def test_save_and_load(self):
        """测试保存和加载"""
        data = MemoryHandler.create_default_personality("test_agent", "test_owner")
        self.assertTrue(self.handler.save("test_agent", data))
        
        loaded = self.handler.load("test_agent")
        self.assertIsNotNone(loaded)
        self.assertEqual(loaded["agent_id"], "test_agent")

    def test_load_nonexistent(self):
        """测试加载不存在的文件"""
        result = self.handler.load("nonexistent")
        self.assertIsNone(result)

    def test_backup(self):
        """测试备份"""
        data = MemoryHandler.create_default_personality("test_agent")
        self.handler.save("test_agent", data)
        
        backup_path = self.handler.backup("test_agent")
        self.assertIsNotNone(backup_path)
        self.assertTrue(os.path.exists(backup_path))

    def test_list_backups(self):
        """测试列出备份"""
        import time
        data = MemoryHandler.create_default_personality("test_agent")
        self.handler.save("test_agent", data)
        self.handler.backup("test_agent")
        time.sleep(1.1)  # 等待时间戳变化
        self.handler.backup("test_agent")
        
        backups = self.handler.list_backups("test_agent")
        self.assertGreaterEqual(len(backups), 1)

    def test_create_default_personality(self):
        """测试创建默认人格"""
        data = MemoryHandler.create_default_personality("agent1", "owner1")
        self.assertEqual(data["agent_id"], "agent1")
        self.assertEqual(data["meta"]["owner"], "owner1")
        self.assertIn("traits", data)
        self.assertEqual(len(data["traits"]), 6)


class TestPersonaCore(unittest.TestCase):
    """PersonaCore 测试"""

    def setUp(self):
        self.test_path = "./test_persona_data"
        self.core = PersonaCore("test_agent", config_path=self.test_path, owner="test")

    def tearDown(self):
        if os.path.exists(self.test_path):
            shutil.rmtree(self.test_path)

    def test_load_and_save(self):
        """测试加载和保存"""
        self.assertTrue(self.core.load())
        self.assertTrue(self.core.is_loaded)
        
        self.assertTrue(self.core.save())
        
        # 重新加载
        core2 = PersonaCore("test_agent", config_path=self.test_path)
        self.assertTrue(core2.load())
        self.assertEqual(core2.get_traits(), self.core.get_traits())

    def test_interact(self):
        """测试互动"""
        self.core.load()
        
        result = self.core.interact("今天心情真好！哈哈哈！", event_type="chat")
        self.assertTrue(result["success"])
        self.assertGreater(result["interaction_count"], 0)

    def test_set_trait(self):
        """测试手动设定系数"""
        self.core.load()
        
        self.core.set_trait("humor", 80, "用户要求")
        self.assertEqual(self.core.get_traits()["humor"], 80)
        
        history = self.core.get_history(trait="humor")
        self.assertGreater(len(history), 0)

    def test_get_traits(self):
        """测试获取系数"""
        self.core.load()
        traits = self.core.get_traits()
        self.assertEqual(len(traits), 6)
        self.assertIn("humor", traits)


if __name__ == "__main__":
    unittest.main()
