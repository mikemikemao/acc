# chapter 1
## 1.1 现代 Agent = LLM + 上下文 + 工具
- LLM 是 Agent 的大脑
- 上下文是 Agent 的当前决策视野
- 工具是 Agent 的感官和手脚
Model 负责理解、推理和决策； Harness 位于 Agent
边界内、 Model 之外，负责组织上下文、工具接口、运行循环和状态，并实施约束、验证与纠正
“LLM + 上下文 + 工具”说明功能组成，“Model + Harness”说明生产实现。
上下文由 Harness 组织后提供给 Model，工具调用由 Model 决策、 Harness 校验和调度，再交给工
具或环境执行。