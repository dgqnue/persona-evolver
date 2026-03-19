#!/usr/bin/env python3
"""
Persona CLI - 智能体人格管理命令行工具

用法：
    python -m persona_evolver.cli show <agent_id>     # 显示当前系数
    python -m persona_evolver.cli radar <agent_id>   # ASCII雷达图
    python -m persona_evolver.cli history <agent_id>  # 历史变化
    python -m persona_evolver.cli set <agent_id> <trait> <value>  # 手动设置系数
    python -m persona_evolver.cli help               # 显示帮助
"""

import sys
import argparse
from pathlib import Path

# 添加项目根目录到路径
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.persona_core import PersonaCore


def format_bar(value: int, width: int = 20) -> str:
    """格式化进度条"""
    filled = int(value * width / 100)
    return "█" * filled + "░" * (width - filled)


def show_traits(agent_id: str, data_dir: str = None) -> None:
    """显示当前性格系数"""
    config_path = data_dir or "./personality_data"
    persona = PersonaCore(agent_id, config_path=config_path)
    
    if not persona.load():
        print(f"❌ 加载失败：找不到智能体 '{agent_id}' 的数据")
        print(f"   请确认数据目录存在：{config_path}")
        return
    
    traits = persona.get_traits()
    meta = {
        "created_at": persona._get_meta("created_at", "未知"),
        "interaction_count": persona.trait_manager.interaction_count if persona.trait_manager else 0
    }
    
    print()
    print(f"╔══════════════════════════════════════════════════╗")
    print(f"║         智能体人格档案：{agent_id:<24}  ║")
    print(f"╠══════════════════════════════════════════════════╣")
    
    trait_names = {
        "enthusiasm": "热情值",
        "introversion": "孤僻值",
        "temper": "暴躁值",
        "rationality": "理性值",
        "humor": "幽默值",
        "mystery": "神秘值"
    }
    
    for trait, name in trait_names.items():
        value = traits.get(trait, 50)
        bar = format_bar(value)
        print(f"║  {name:8} │ {bar} │ {value:3}  ║")
    
    print(f"╠══════════════════════════════════════════════════╣")
    print(f"║  互动次数：{meta['interaction_count']:<32}  ║")
    print(f"╚══════════════════════════════════════════════════╝")
    print()


def show_radar(agent_id: str, data_dir: str = None) -> None:
    """显示ASCII雷达图"""
    config_path = data_dir or "./personality_data"
    persona = PersonaCore(agent_id, config_path=config_path)
    
    if not persona.load():
        print(f"❌ 加载失败：找不到智能体 '{agent_id}' 的数据")
        return
    
    traits = persona.get_traits()
    
    # 雷达图标签
    labels = ["热情", "孤僻", "暴躁", "理性", "幽默", "神秘"]
    values = [
        traits.get("enthusiasm", 50),
        traits.get("introversion", 50),
        traits.get("temper", 50),
        traits.get("rationality", 50),
        traits.get("humor", 50),
        traits.get("mystery", 50)
    ]
    
    print()
    print(f"       {labels[0]:4} ({values[0]:3})")
    print(f"            ▲")
    print(f"            │")
    print(f"   {labels[1]:4}({values[1]:3})◄────────────────►{labels[5]}({values[5]:3})")
    print(f"   左下                          右上")
    print(f"            │")
    print(f"       ◄────┼────►")
    print(f"  {labels[2]}({values[2]:3})       │      {labels[4]}({values[4]:3})")
    print(f"   左上                          右下")
    print(f"            │")
    print(f"            ▼")
    print(f"       {labels[3]:4} ({values[3]:3})")
    print()
    print(f"  📊 智能体：{agent_id}  人格雷达图")
    print()
    
    # 数值对照表
    print("  详细数值：")
    for i, (label, val) in enumerate(zip(labels, values)):
        bar = format_bar(val, 15)
        status = "低" if val < 35 else "高" if val > 65 else "中"
        print(f"    {label}: {bar} {val:3} ({status})")
    print()


def show_history(agent_id: str, data_dir: str = None, limit: int = 10) -> None:
    """显示历史变化"""
    config_path = data_dir or "./personality_data"
    persona = PersonaCore(agent_id, config_path=config_path)
    
    if not persona.load():
        print(f"❌ 加载失败：找不到智能体 '{agent_id}' 的数据")
        return
    
    history = persona.get_history(limit=limit)
    
    print()
    print(f"╔══════════════════════════════════════════════════╗")
    print(f"║           人格演化历史：{agent_id:<26}   ║")
    print(f"╠══════════════════════════════════════════════════╣")
    
    if not history:
        print(f"║  暂无历史记录                                     ║")
    else:
        for entry in reversed(history):
            trait = entry.get("trait", "unknown")
            old_val = entry.get("old_value", 0)
            new_val = entry.get("new_value", 0)
            change = "↑" if new_val > old_val else "↓" if new_val < old_val else "→"
            trigger = entry.get("trigger", "unknown")
            ts = entry.get("timestamp", "")[:19]  # 去掉毫秒
            
            trait_names = {
                "enthusiasm": "热情",
                "introversion": "孤僻", 
                "temper": "暴躁",
                "rationality": "理性",
                "humor": "幽默",
                "mystery": "神秘"
            }
            trait_cn = trait_names.get(trait, trait)
            
            print(f"║  {ts}                         ║")
            print(f"║    {trait_cn}: {old_val:3} {change} {new_val:3}  ({trigger:<12})      ║")
    
    print(f"╚══════════════════════════════════════════════════╝")
    print()


def set_trait(agent_id: str, trait: str, value: int, data_dir: str = None, reason: str = None) -> None:
    """手动设置系数"""
    config_path = data_dir or "./personality_data"
    persona = PersonaCore(agent_id, config_path=config_path)
    
    if not persona.load():
        print(f"❌ 加载失败：找不到智能体 '{agent_id}' 的数据")
        return
    
    success = persona.set_trait(trait, value, reason)
    
    if success:
        persona.save()
        new_traits = persona.get_traits()
        print(f"✅ 已设置 {agent_id} 的 {trait} = {value}")
        print(f"   当前值：{new_traits.get(trait, value)}")
    else:
        print(f"❌ 设置失败：无效的 trait '{trait}'")
        print(f"   有效 trait：enthusiasm, introversion, temper, rationality, humor, mystery")


def main():
    parser = argparse.ArgumentParser(
        description="Persona Evolver - 智能体人格管理工具",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例：
  python -m persona_evolver.cli show my_agent          # 显示系数
  python -m persona_evolver.cli radar my_agent         # 雷达图
  python -m persona_evolver.cli history my_agent        # 历史记录
  python -m persona_evolver.cli set my_agent humor 80   # 设置幽默值
        """
    )
    
    parser.add_argument("--data-dir", "-d", default=None, 
                        help="数据目录路径")
    parser.add_argument("command", choices=["show", "radar", "history", "set", "help"],
                        help="命令：show=显示系数, radar=雷达图, history=历史, set=设置")
    parser.add_argument("agent_id", nargs="?", help="智能体ID")
    parser.add_argument("trait", nargs="?", help="trait名称（set命令用）")
    parser.add_argument("value", nargs="?", type=int, help="目标值（set命令用）")
    
    args = parser.parse_args()
    
    if args.command == "help":
        parser.print_help()
        return
    
    if not args.agent_id:
        print("❌ 错误：需要指定 agent_id")
        parser.print_help()
        return
    
    if args.command == "set":
        if not args.trait or args.value is None:
            print("❌ 错误：set 命令需要 trait 和 value")
            return
        set_trait(args.agent_id, args.trait, args.value, args.data_dir, 
                  reason=f"CLI手动设置")
    elif args.command == "show":
        show_traits(args.agent_id, args.data_dir)
    elif args.command == "radar":
        show_radar(args.agent_id, args.data_dir)
    elif args.command == "history":
        show_history(args.agent_id, args.data_dir)


if __name__ == "__main__":
    main()
