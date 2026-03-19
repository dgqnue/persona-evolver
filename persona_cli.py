#!/usr/bin/env python3
"""
Persona Evolver - CLI 工具

用法：
    python persona_cli.py show                    # 显示当前系数
    python persona_cli.py radar                 # 显示 ASCII 雷达图
    python persona_cli.py history [N]           # 显示最近 N 条历史
    python persona_cli.py set <trait> <value>    # 手动设置系数
    python persona_cli.py backup                 # 创建备份
"""

import argparse
import sys
import os
from pathlib import Path

# 添加父目录到路径，方便导入
sys.path.insert(0, str(Path(__file__).parent))

from persona_core import PersonaCore
from memory_handler import MemoryHandler


# 系数显示配置
TRAIT_LABELS = {
    "enthusiasm": "热情值",
    "introversion": "内向值",
    "temper": "暴躁值",
    "rationality": "理性值",
    "humor": "幽默值",
    "mystery": "神秘值",
}

TRAIT_EMOJI = {
    "enthusiasm": "🔥",
    "introversion": "🌙",
    "temper": "⚡",
    "rationality": "🧠",
    "humor": "😂",
    "mystery": "🎭",
}


def show_traits(persona: PersonaCore):
    """显示当前系数"""
    traits = persona.get_traits()
    
    print(f"\n{persona.agent_id} 的人格特质")
    print("=" * 40)
    
    for trait, value in traits.items():
        label = TRAIT_LABELS.get(trait, trait)
        emoji = TRAIT_EMOJI.get(trait, "")
        
        # 进度条
        bar_len = 20
        filled = int(value / 100 * bar_len)
        bar = "█" * filled + "░" * (bar_len - filled)
        
        print(f"{emoji} {label:8s} [{bar}] {value:3d}")
    
    print("=" * 40)
    print(f"互动次数：{persona.interaction_count}")


def show_radar(persona: PersonaCore):
    """显示 ASCII 雷达图"""
    traits = persona.get_traits()
    
    # 准备数据（按固定顺序）
    order = ["enthusiasm", "humor", "rationality", "temper", "introversion", "mystery"]
    labels = [TRAIT_LABELS[t][:2] for t in order]
    values = [traits[t] for t in order]
    
    print(f"\n{persona.agent_id} - 性格雷达图")
    print("=" * 50)
    
    # ASCII 雷达图
    # 半径 10，每格代表 5 分
    max_val = 100
    radius = 10
    
    def get_char(value: int, angle_idx: int, radius_idx: int) -> str:
        """返回雷达图上某点应该显示的字符"""
        angle_range = 6  # 6个维度
        angle_step = 360 / angle_range
        
        # 计算该半径下该角度的目标值
        target = (radius_idx / radius) * max_val
        
        # 当前维度的值
        current = values[angle_idx]
        
        # 接近目标值时显示
        if abs(current - target) < 8:
            if radius_idx == int(current / max_val * radius):
                return "●"
            return "○"
        return " "
    
    # 绘制雷达图
    for r in range(radius, -1, -1):
        row = []
        for angle in range(6):
            if r == radius:
                char = labels[angle]
            else:
                char = get_char(values[angle], angle, r)
            row.append(f"{char:^6s}")
        
        if r == radius:
            print(" " * 8 + "".join(row))
        elif r == 0:
            print(" " * 10 + "─" * 36)
        else:
            print(f"{r*10:3d} " + "".join(row))
    
    # 标签
    print(" " * 10 + "".join(f"{l:^6s}" for l in labels))
    print(" " * 10 + f"数值：{' / '.join(str(v) for v in values)}")
    print("=" * 50)


def show_history(persona: PersonaCore, limit: int = 10):
    """显示历史变化"""
    history = persona.get_history(limit=limit)
    
    print(f"\n{persona.agent_id} - 最近 {len(history)} 条历史记录")
    print("=" * 60)
    
    if not history:
        print("(暂无历史记录)")
        return
    
    for entry in reversed(history):
        timestamp = entry["timestamp"][:16].replace("T", " ")
        trait = entry["trait"]
        old_val = entry["old_value"]
        new_val = entry["new_value"]
        trigger = entry.get("trigger", "unknown")
        
        label = TRAIT_LABELS.get(trait, trait)
        emoji = TRAIT_EMOJI.get(trait, "")
        
        if trigger.startswith("compacted"):
            # 压缩记录
            print(f"{timestamp} [{emoji} {label}] (已压缩)")
        else:
            # 正常记录
            diff = new_val - old_val
            sign = "+" if diff > 0 else ""
            print(f"{timestamp} [{emoji} {label}] {old_val} → {new_val} ({sign}{diff}) [{trigger}]")
    
    print("=" * 60)


def set_trait(persona: PersonaCore, trait: str, value: int):
    """设置系数"""
    if trait not in TRAIT_LABELS:
        print(f"错误：未知的系数 {trait}")
        print(f"可选：{', '.join(TRAIT_LABELS.keys())}")
        return False
    
    old_value = persona.get_traits()[trait]
    persona.set_trait(trait, value, reason="cli_manual")
    persona.save()
    
    print(f"\n✅ 已设置 {TRAIT_LABELS[trait]}：{old_value} → {value}")
    return True


def create_backup(persona: PersonaCore):
    """创建备份"""
    backup_path = persona.backup()
    print(f"\n✅ 备份已创建：{backup_path}")


def main():
    parser = argparse.ArgumentParser(
        description="Persona Evolver CLI - 查看和管理智能体人格",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例：
    python persona_cli.py show                  # 查看人格系数
    python persona_cli.py radar                 # 查看雷达图
    python persona_cli.py history 20            # 查看最近20条历史
    python persona_cli.py set humor 80          # 设置幽默值为80
    python persona_cli.py backup                # 创建备份
        """
    )
    
    parser.add_argument(
        "--agent", "-a",
        default="皮皮虾",
        help="智能体ID (默认: 皮皮虾)"
    )
    
    parser.add_argument(
        "--data-dir", "-d",
        default=None,
        help="数据目录 (默认: ~/.persona-evolver/)"
    )
    
    subparsers = parser.add_subparsers(dest="command", help="子命令")
    
    # show 子命令
    subparsers.add_parser("show", help="显示当前人格系数")
    
    # radar 子命令
    subparsers.add_parser("radar", help="显示 ASCII 雷达图")
    
    # history 子命令
    history_parser = subparsers.add_parser("history", help="显示历史变化")
    history_parser.add_argument("limit", nargs="?", type=int, default=10, help="显示条数")
    
    # set 子命令
    set_parser = subparsers.add_parser("set", help="设置系数")
    set_parser.add_argument("trait", help="系数名 (enthusiasm/introversion/temper/rationality/humor/mystery)")
    set_parser.add_argument("value", type=int, help="目标值 (0-100)")
    
    # backup 子命令
    subparsers.add_parser("backup", help="创建备份")
    
    args = parser.parse_args()
    
    # 默认显示帮助
    if not args.command:
        parser.print_help()
        return
    
    # 初始化 PersonaCore
    try:
        persona = PersonaCore(args.agent, data_dir=args.data_dir)
        persona.load()
    except Exception as e:
        print(f"错误：无法加载人格数据 - {e}")
        return
    
    # 执行命令
    if args.command == "show":
        show_traits(persona)
    elif args.command == "radar":
        show_radar(persona)
    elif args.command == "history":
        show_history(persona, args.limit)
    elif args.command == "set":
        set_trait(persona, args.trait, args.value)
    elif args.command == "backup":
        create_backup(persona)


if __name__ == "__main__":
    main()
