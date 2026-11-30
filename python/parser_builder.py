import argparse

def build_parser():
    parser = argparse.ArgumentParser(
        prog="main.py",
        description="上下文感知 AI Agent（第一章 实验 1.1：上下文消融实验）",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        "--mode", choices=["single", "ablation", "interactive"],
        default="interactive", help="运行模式",
    )
    parser.add_argument("--task", type=str, help="要执行的任务")
    parser.add_argument(
        "--provider", choices=["doubao", "kimi", "ollama"],
        default="ollama", help="LLM 提供商",
    )
    parser.add_argument("--output", type=str, help="结果输出文件")
    return parser


def parse(*argv):
    """用给定参数跑一次解析，不依赖 sys.argv"""
    print(f"\n>>> 输入 argv = {list(argv)}")
    args = build_parser().parse_args(list(argv))
    print(f"<<< 解析结果 = {vars(args)}")
    return args
