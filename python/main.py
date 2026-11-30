import argparse

def main():
    """Main function"""
    parser = argparse.ArgumentParser(
        description="上下文感知 AI Agent（第一章 实验 1.1：上下文消融实验）",
        epilog="""示例：
    # 交互模式（默认）
    python main.py

    # 运行完整消融实验（五种上下文模式对照）
    python main.py --mode ablation

    # 多案例消融对照，输出结果到指定文件
    python main.py --mode ablation --cases 3 --output my_ablation.json

    # 只对比“完整上下文”与“无历史消息”两种模式
    python main.py --mode ablation --ablation-modes full no_history

    # 单任务执行，指定上下文模式与提供商
    python main.py --mode single --task "把 1000 美元换算成欧元、英镑、日元并求平均值" \\
        --context-mode full --provider doubao
    """,
        formatter_class=argparse.RawDescriptionHelpFormatter
    )

if __name__ == "__main__":
    main()