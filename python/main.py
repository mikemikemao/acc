import argparse
import sys
import os
from config import Config,SUPPORTED_PROVIDERS
from agentbook.providers.resolution import resolve_backend
import logging

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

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
    parser.add_argument(
        "--mode",
        choices=["single", "ablation", "interactive"],
        default="interactive",
        help="运行模式：single=单任务，ablation=消融实验，interactive=交互式（默认）"
    )
    parser.add_argument(
        "--task",
        type=str,
        help="要执行的任务/问题（用于 single 模式；不提供则从示例任务中选择）"
    )
    parser.add_argument(
        "--context-mode",
        choices=["full", "no_history", "no_reasoning", "no_tool_calls", "no_tool_results"],
        default="full",
        help="single 模式下的上下文模式：full=完整；no_history=无历史消息；"
             "no_reasoning=无思考过程；no_tool_calls=无工具定义；no_tool_results=无工具执行结果"
    )
    parser.add_argument(
        "--ablation-modes",
        nargs="+",
        choices=["full", "no_history", "no_reasoning", "no_tool_calls", "no_tool_results"],
        help="消融实验中要测试的上下文模式（默认测试全部五种）"
    )
    parser.add_argument(
        "--cases",
        type=int,
        default=1,
        help="消融实验运行的案例数量（默认 1；>1 时在多个示例任务上做跨模式对照）"
    )
    parser.add_argument(
        "--provider",
        choices=SUPPORTED_PROVIDERS,
        default=Config.LLM_PROVIDER,
        help="LLM 提供商（默认读取 .env 的 LLM_PROVIDER，未设置时为 doubao；openrouter 或缺失主 key 时经 OpenRouter 兜底；ollama 为本地免费）"
    )
    parser.add_argument(
        "--model",
        type=str,
        help="使用的模型名称（可选，不指定则使用该提供商的默认模型）"
    )
    parser.add_argument(
        "--api-key",
        type=str,
        help="LLM 提供商的 API Key（也可通过对应环境变量设置，例如 DASHSCOPE_API_KEY、SILICONFLOW_API_KEY、ARK_API_KEY、MOONSHOT_API_KEY、DEEPSEEK_API_KEY 或 ZHIPU_API_KEY；缺失主 key 时可用 OPENROUTER_API_KEY 兜底）"
    )
    parser.add_argument(
        "--output",
        type=str,
        help="结果输出文件路径（single 模式为 JSON 结果，ablation 模式为原始结果 JSON）"
    )
    args = parser.parse_args()
    key = os.getenv("MAAS_API_KEY")
    # The registry knows each provider's key variables, the OpenRouter fallback
    # and which providers need no key at all, so resolve through it rather than
    # maintaining a per-provider chain here. An explicit --api-key still wins.
    try:
        backend = resolve_backend("maas", model="single", api_key=key)
    except ValueError as exc:
        logger.error(str(exc))
        sys.exit(1)

    api_key = key or ""
    if backend.using_openrouter and backend.provider != "openrouter" and not args.api_key:
        logger.info(
            f"{args.provider} API key not set; falling back to OpenRouter "
            "(OPENROUTER_API_KEY). Set the provider key to use it directly."
        )
    elif not args.api_key:
        # Pass the resolved key through; ContextAwareAgent re-resolves and an
        # empty value would send it down the fallback path instead.
        api_key = backend.api_key

if __name__ == "__main__":
    main()