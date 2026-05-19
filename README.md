# Multi-Agent Ops (LangChain 1.2.14)

使用 **LangChain==1.2.14** 实现四种可独立运行的运维多 Agent 协作模式：

- `src/supervisor_mode.py`（Supervisor）
- `src/swarm_mode.py`（Swarm）
- `src/mesh_mode.py`（Mesh）
- `src/pipeline_mode.py`（Pipeline）

公共组件在 `src/common.py`：`OpsContext`、`OpsAgent`、默认运维 agents、报告输出。

## 安装

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## 分别运行

```bash
python src/supervisor_mode.py
python src/swarm_mode.py
python src/mesh_mode.py
python src/pipeline_mode.py
```
