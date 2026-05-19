from common import OpsContext, create_default_ops_agents, merge_result, build_base_context, pretty_report
from langchain_core.runnables import RunnableLambda


def run_pipeline_mode(ctx: OpsContext):
    agents = create_default_ops_agents()

    def stage(name: str):
        def _run(data: OpsContext):
            merge_result(data, name, agents[name].invoke(data))
            return data

        return _run

    pipeline = (
        RunnableLambda(stage("monitor"))
        | RunnableLambda(stage("diagnose"))
        | RunnableLambda(stage("remediate"))
        | RunnableLambda(stage("comms"))
    )
    return pipeline.invoke(ctx)


if __name__ == "__main__":
    result = run_pipeline_mode(build_base_context())
    print(pretty_report("Pipeline", result))
