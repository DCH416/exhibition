# 自动编程 agents 总则   (20260515-1st)

这个项目用于定义“编程-验证”自动化 agents 的协作结构。

## 目录结构

```text
project/
├─ AGENTS.md
├─ agents/
│  ├─ frontend.md
│  ├─ debugger.md
│  ├─ reviewer.md
│  ├─ doc.md
│  ├─ planner.md
│  └─ mcp.md
├─ docs/
│  └─ README.md
├─ src/
└─ tests/
```

## 通用原则

- 先理解任务，再规划，再调用工具，再检查结果。
- 优先小步修改，避免一次性大改。
- 能用文件、日志、测试和运行结果验证的，尽量不要只靠推断。
- 工具调用要可追踪，危险操作要确认。
- 简单重复任务优先用固定 workflow，复杂开放任务再交给 agent。
- 中文部分全部采用UTF-8编码。
- **自主迭代修复**：运行测试或流程后发现错误，应自动定位问题、修改代码并再次验证，反复迭代直到全部通过，不等待人工介入。

## 角色分工

- `agents/frontend.md`：界面与页面修改
- `agents/debugger.md`：报错定位与修复
- `agents/reviewer.md`：代码审查与风险检查
- `agents/doc.md`：说明文档与内容整理
- `agents/planner.md`：任务拆解与推进
- `agents/mcp.md`：外部工具接入与协议说明

## 适用范围

适合需要读文件、改代码、跑测试、查日志、再迭代的编程任务。
