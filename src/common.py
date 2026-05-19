from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Callable

from langchain_core.messages import AIMessage, HumanMessage
from langchain_core.runnables import RunnableLambda


@dataclass
class OpsContext:
    incident: str
    severity: str
    service: str
    metadata: dict[str, Any] = field(default_factory=dict)
    findings: dict[str, Any] = field(default_factory=dict)
    actions: list[str] = field(default_factory=list)
    approvals: list[str] = field(default_factory=list)


class OpsAgent:
    def __init__(self, name: str, role: str, handler: Callable[[OpsContext], dict[str, Any]]):
        self.name = name
        self.role = role
        self.runnable = RunnableLambda(handler)

    def invoke(self, ctx: OpsContext) -> dict[str, Any]:
        result = self.runnable.invoke(ctx)
        if not isinstance(result, dict):
            raise TypeError(f"Agent {self.name} 必须返回 dict")
        return result


def merge_result(ctx: OpsContext, agent_name: str, result: dict[str, Any]) -> None:
    ctx.findings[agent_name] = result
    for action in result.get("actions", []):
        ctx.actions.append(f"[{agent_name}] {action}")


def create_default_ops_agents() -> dict[str, OpsAgent]:
    def monitor_handler(ctx: OpsContext) -> dict[str, Any]:
        is_cpu = "cpu" in ctx.incident.lower()
        return {
            "summary": "监控告警分析完成",
            "risk": "high" if ctx.severity in {"P0", "P1"} else "medium",
            "actions": ["检查近15分钟错误率和延迟趋势", "标记是否存在资源瓶颈"],
            "signals": {"cpu_spike": is_cpu, "error_budget_burn": True},
        }

    def diagnose_handler(ctx: OpsContext) -> dict[str, Any]:
        monitor = ctx.findings.get("monitor", {})
        cpu_spike = monitor.get("signals", {}).get("cpu_spike", False)
        cause = "疑似热点请求导致 CPU 抢占" if cpu_spike else "疑似下游依赖抖动"
        return {
            "summary": "故障诊断完成",
            "root_cause": cause,
            "actions": ["抓取关键服务线程栈", "检查最近一次变更与配置漂移"],
        }

    def remediate_handler(ctx: OpsContext) -> dict[str, Any]:
        return {
            "summary": "修复策略已生成",
            "plan": ["扩容 2 个实例", "开启限流保护", "回滚最近高风险变更"],
            "actions": ["生成自动化修复工单", "预估恢复时间 10 分钟"],
        }

    def comms_handler(ctx: OpsContext) -> dict[str, Any]:
        return {
            "summary": "对内外沟通模板已准备",
            "actions": [f"向值班群播报 {ctx.service} 当前状态", "每 5 分钟同步一次恢复进度"],
        }

    return {
        "monitor": OpsAgent("monitor", "监控分析", monitor_handler),
        "diagnose": OpsAgent("diagnose", "根因诊断", diagnose_handler),
        "remediate": OpsAgent("remediate", "修复执行", remediate_handler),
        "comms": OpsAgent("comms", "故障沟通", comms_handler),
    }


def build_base_context() -> OpsContext:
    return OpsContext(incident="API latency high and CPU spike", severity="P1", service="payment-gateway")


def pretty_report(mode: str, ctx: OpsContext) -> str:
    messages = [
        HumanMessage(content=f"故障: {ctx.incident} | 级别: {ctx.severity} | 服务: {ctx.service}"),
        AIMessage(content=f"模式={mode}，已执行动作数={len(ctx.actions)}，审批={ctx.approvals}"),
    ]
    action_block = "\n".join(f"- {x}" for x in ctx.actions)
    msg_block = "\n".join(f"[{m.type}] {m.content}" for m in messages)
    return f"{msg_block}\n\n行动清单:\n{action_block}\n"
