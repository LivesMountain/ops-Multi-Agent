from common import OpsContext, create_default_ops_agents, merge_result, build_base_context, pretty_report


def run_mesh_mode(ctx: OpsContext):
    agents = create_default_ops_agents()
    graph = {
        "monitor": ["diagnose", "remediate"],
        "diagnose": ["remediate", "comms"],
        "remediate": ["comms"],
        "comms": [],
    }
    queue = ["monitor"]
    visited = set()
    while queue:
        current = queue.pop(0)
        if current in visited:
            continue
        visited.add(current)
        merge_result(ctx, current, agents[current].invoke(ctx))
        for neighbor in graph[current]:
            if neighbor not in visited:
                queue.append(neighbor)
    ctx.metadata["mesh_path"] = list(visited)
    return ctx


if __name__ == "__main__":
    result = run_mesh_mode(build_base_context())
    print(pretty_report("Mesh", result))
