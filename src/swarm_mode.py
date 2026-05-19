from common import OpsContext, create_default_ops_agents, merge_result, build_base_context, pretty_report


def run_swarm_mode(ctx: OpsContext):
    agents = create_default_ops_agents()
    shared_board = {"hypothesis": [], "votes": {}}
    for round_id in range(2):
        for name in ["monitor", "diagnose", "remediate", "comms"]:
            result = agents[name].invoke(ctx)
            merge_result(ctx, name, result)
            shared_board["hypothesis"].append(f"r{round_id}-{name}:{result.get('summary', '')}")
            shared_board["votes"][name] = shared_board["votes"].get(name, 0) + 1
    ctx.metadata["swarm_board"] = shared_board
    ctx.approvals.append("swarm: 多 agent 达成一致执行修复")
    return ctx


if __name__ == "__main__":
    result = run_swarm_mode(build_base_context())
    print(pretty_report("Swarm", result))
