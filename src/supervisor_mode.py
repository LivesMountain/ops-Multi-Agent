from common import OpsContext, create_default_ops_agents, merge_result, build_base_context, pretty_report


def run_supervisor_mode(ctx: OpsContext):
    agents = create_default_ops_agents()
    for name in ["monitor", "diagnose", "remediate", "comms"]:
        merge_result(ctx, name, agents[name].invoke(ctx))
    if ctx.severity in {"P0", "P1"}:
        ctx.approvals.append("supervisor: 已批准紧急变更窗口")
    return ctx


if __name__ == "__main__":
    result = run_supervisor_mode(build_base_context())
    print(pretty_report("Supervisor", result))
