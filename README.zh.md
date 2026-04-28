# ROSClaw-Native MoveIt2 MCP 服务器

[![ROS 2](https://img.shields.io/badge/ROS_2-Humble|Jazzy-blue.svg)](https://docs.ros.org)
[![Python](https://img.shields.io/badge/Python-3.10+-blue.svg)](https://www.python.org/)
[![License](https://img.shields.io/badge/License-Apache_2.0-green.svg)](https://opensource.org/licenses/Apache-2.0)
[![MCP](https://img.shields.io/badge/MCP-Protocol-purple.svg)](https://modelcontextprotocol.io/)

> 生产级 MoveIt2 运动规划 MCP 服务器，深度集成 ROSClaw 具身智能操作系统
> **"教导一次，任意实体运行。共享技能，重塑现实。"**

[English Documentation](README.md) | [官方文档](https://docs.rosclaw.org/moveit2-mcp)

---

## 概述

`rosclaw-moveit2-mcp` 是一个 ROSClaw-Native MCP（模型上下文协议）服务器，它架起了大型语言模型（LLM）与 MoveIt2 机械臂运动规划之间的桥梁。它实现了 6 大 ROSClaw-Native 标准，为生产级具身智能应用提供企业级可靠性。

### 核心特性

- **异步 ROS 2 动作**：使用 async/await 的非阻塞动作客户端
- **飞轮就绪响应**：结构化 JSON，支持数据飞轮自动采集
- **数字孪生防火墙**：真实执行前基于 MuJoCo 的安全验证
- **优雅抢占**：支持任务取消的活动任务跟踪
- **状态感知交互**：本地状态机防止无效操作
- **语义空间绑定**：TF2 集成，将 3D 数学从 LLM 抽象出来

### 支持的机器人

- 优傲机器人 UR5/UR5e
- Franka Emika Panda
- Kinova Gen3
- 任何配置了 MoveIt2 的机器人

---

## 安装

### 前置要求

- ROS 2 Humble 或 Jazzy
- Python 3.10+
- 已安装 MoveIt2

### 从 PyPI 安装

```bash
pip install rosclaw-moveit2-mcp
```

### 从源码安装

```bash
git clone https://github.com/ros-claw/rosclaw-moveit2-mcp.git
cd rosclaw-moveit2-mcp
pip install -e ".[dev]"
```

---

## 快速开始

### 1. 启动 ROS 2 和 MoveIt2

```bash
# 终端 1：启动 ROS 2
source /opt/ros/humble/setup.bash
ros2 launch your_robot_moveit_config demo.launch.py
```

### 2. 启动 MCP 服务器

```bash
# 终端 2：启动 MCP 服务器
rosclaw-moveit2-mcp
```

或使用显式传输方式：

```bash
python -m rosclaw_moveit2_mcp.server --transport stdio
```

### 3. 配置 MCP 客户端

添加到你的 MCP 客户端配置（例如 Claude Desktop）：

```json
{
  "mcpServers": {
    "rosclaw-moveit2": {
      "command": "rosclaw-moveit2-mcp",
      "transportType": "stdio"
    }
  }
}
```

---

## 可用工具

| 工具 | 描述 | ROSClaw 标准 |
|------|-------------|------------------|
| `moveit_get_state` | 获取当前机器人关节状态 | 状态感知 |
| `moveit_plan_and_execute_pose` | 移动到笛卡尔位姿 | 异步动作 |
| `moveit_plan_and_execute_pose_firewalled` | 带 MuJoCo 验证的移动 | 防火墙 |
| `moveit_cancel_action` | 取消活动运动 | 抢占 |
| `moveit_lookup_tf_pose` | TF2 语义位姿查询 | TF2 绑定 |
| `moveit_get_active_tasks` | 列出活动运动 | 状态感知 |

---

## 使用示例

### 基础运动规划

```python
# 将末端执行器移动到指定位姿
result = await moveit_plan_and_execute_pose(
    x=0.5, y=0.2, z=0.3,
    qx=0.0, qy=0.0, qz=0.0, qw=1.0,
    target_object_name="拿起苹果",
    planning_group="panda_arm"
)
```

### 语义空间绑定

```python
# 使用 TF 坐标系替代坐标值
result = await moveit_plan_and_execute_pose(
    x=0, y=0, z=0,  # 被 TF 查询覆盖
    target_tf_frame="apple_link",  # 自动位姿查询
    target_object_name="从桌子上拿起苹果"
)
```

### 防火墙执行（数字孪生验证）

```python
# 在真实执行前于 MuJoCo 中验证
result = await moveit_plan_and_execute_pose_firewalled(
    x=0.5, y=0.2, z=0.3,
    target_object_name="安全拾取操作"
)
# 返回结果中包含 result.firewall_validated 验证状态
```

### 取消活动运动

```python
# 抢占正在运行的运动
result = await moveit_cancel_action(
    task_id="abc12345"
)
```

---

## ROSClaw-Native 六大标准

### 1. 异步 ROS 2 动作

使用 `rclpy.action.ActionClient` 和 async/await 的非阻塞动作客户端：

```python
# 非阻塞执行
result = await moveit_client.plan_and_execute_pose(...)
# 其他操作可以并发运行
```

### 2. 飞轮就绪响应

所有响应都是结构化 JSON，便于数据飞轮采集：

```json
{
  "status": "SUCCEEDED",
  "action_id": "abc12345",
  "action_type": "plan_and_execute_pose",
  "semantic_goal": "拿起苹果",
  "timestamp_start": 1234567890.0,
  "timestamp_end": 1234567895.0,
  "duration_seconds": 5.0,
  "pose_target": {...},
  "execution": {
    "success": true,
    "error_code": null,
    "error_message": null
  },
  "safety": {
    "firewall_validated": true,
    "violations": []
  }
}
```

### 3. 防火墙集成

真实执行前基于 MuJoCo 的验证：

```python
@mujoco_firewall(
    model_path="src/rosclaw/specs/panda.xml",
    safety_level=SafetyLevel.STRICT
)
async def moveit_plan_and_execute_pose_firewalled(...):
    # 仅在 MuJoCo 验证通过后执行
```

### 4. 优雅抢占

取消活动运动而不造成系统不稳定：

```python
async def cancel_action(self, task_id: str) -> Dict[str, Any]:
    goal_handle = self._active_tasks[task_id]
    cancel_future = goal_handle.cancel_goal_async()
    cancel_result = await self._await_future(cancel_future)
```

### 5. 状态感知交互

本地状态机防止无效操作：

```python
if self.state.is_moving:
    return MoveItActionResult(
        status=ActionStatus.REJECTED,
        error_message="机器人正在执行运动，请先取消当前任务。"
    )
```

### 6. 语义空间绑定

TF2 集成将 3D 数学从 LLM 抽象出来：

```python
# LLM 只需提供语义坐标系名称
pose = await lookup_tf_pose("kitchen_table", "base_link")
# 无需处理四元数数学！
```

---

## 系统架构

```
┌─────────────────────────────────────────────────────────────┐
│                    LLM 智能体 (Claude 等)                     │
└─────────────────────────────────────────────────────────────┘
                              │ MCP 协议
                              ▼
┌─────────────────────────────────────────────────────────────┐
│              ROSClaw-Native MoveIt2 MCP 服务器              │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────────┐  │
│  │ 异步动作     │  │ 状态机       │  │ TF2 语义绑定     │  │
│  │ 客户端       │  │              │  │                  │  │
│  └──────────────┘  └──────────────┘  └──────────────────┘  │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────────┐  │
│  │ 飞轮 JSON    │  │ 防火墙       │  │ 抢占支持         │  │
│  │ 响应         │  │ 验证         │  │                  │  │
│  └──────────────┘  └──────────────┘  └──────────────────┘  │
└─────────────────────────────────────────────────────────────┘
                              │ ROS 2 Actions
                              ▼
┌─────────────────────────────────────────────────────────────┐
│                      MoveIt2 运动规划器                      │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────┐
│                       物理机械臂                             │
└─────────────────────────────────────────────────────────────┘
```

---

## 配置

### 环境变量

| 变量 | 默认值 | 描述 |
|----------|---------|-------------|
| `ROS_NAMESPACE` | `` | ROS 命名空间前缀 |
| `MOVEIT_PLANNING_GROUP` | `panda_arm` | 默认规划组 |
| `FIREWALL_MODEL_PATH` | `panda.xml` | MuJoCo 验证模型 |
| `FIREWALL_SAFETY_LEVEL` | `STRICT` | 安全验证级别 |

### 机器人配置

创建 `robot_config.yaml`：

```yaml
planning_groups:
  - name: panda_arm
    base_link: panda_link0
    end_effector: panda_hand
    
joint_limits:
  panda_joint1:
    min: -2.8973
    max: 2.8973
    
firewall:
  model_path: "models/panda.xml"
  safety_level: STRICT
  collision_pairs:
    - ["panda_hand", "obstacles"]
```

---

## 开发

### 搭建开发环境

```bash
git clone https://github.com/ros-claw/rosclaw-moveit2-mcp.git
cd rosclaw-moveit2-mcp

# 创建虚拟环境
python -m venv .venv
source .venv/bin/activate

# 安装开发依赖
pip install -e ".[dev]"
```

### 运行测试

```bash
# 运行所有测试
pytest

# 带覆盖率运行
pytest --cov=rosclaw_moveit2_mcp --cov-report=term-missing

# 运行特定测试
pytest tests/test_firewall.py -v
```

### 代码质量

```bash
# 格式化代码
ruff format .

# 检查代码规范
ruff check .

# 类型检查
mypy src/rosclaw_moveit2_mcp
```

---

## 数据飞轮集成

所有动作结果都结构化以便自动数据飞轮采集：

```python
{
    "status": "SUCCEEDED",
    "semantic_goal": "拿起苹果",
    "pose_target": {...},
    "trajectory": {...},
    "execution": {...},
    "safety": {...}
}
```

这些数据用于：
- **技能学习**：VLA 模型训练
- **故障分析**：自动根因分析
- **策略改进**：RL 微调

---

## 安全特性

### 数字孪生防火墙

所有运动在真实执行前都在 MuJoCo 中验证：

```python
@mujoco_firewall(
    model_path="panda.xml",
    safety_level=SafetyLevel.STRICT
)
```

### 自碰撞预防

MoveIt2 内置的自碰撞检查。

### 关节限位执行

ROSClaw 防火墙强制执行硬件限位。

### 紧急停止

通过 `moveit_cancel_action()` 立即取消。

---

## 故障排除

### 服务器无法启动

```bash
# 检查 ROS 2 环境
echo $ROS_DISTRO
source /opt/ros/humble/setup.bash

# 检查 MoveIt2 是否运行
ros2 topic list | grep move_action
```

### 运动规划失败

```bash
# 检查机器人状态
ros2 topic echo /joint_states

# 验证规划组
ros2 service call /planning_scene moveit_msgs/srv/GetPlanningScene
```

### TF 查询失败

```bash
# 检查 TF 树
ros2 run tf2_tools view_frames

# 监听特定变换
ros2 topic echo /tf
```

---

## 贡献指南

我们欢迎贡献！请参阅 [CONTRIBUTING.md](CONTRIBUTING.md) 了解指南。

### 开发工作流

1. Fork 仓库
2. 创建功能分支 (`git checkout -b feature/amazing-feature`)
3. 提交更改 (`git commit -m '添加 amazing 功能'`)
4. 推送到分支 (`git push origin feature/amazing-feature`)
5. 发起 Pull Request

---

## 相关项目

- [rosclaw-nav2-mcp](https://github.com/ros-claw/rosclaw-nav2-mcp) - 导航 MCP 服务器
- [rosclaw-firewall](https://github.com/ros-claw/rosclaw-firewall) - 数字孪生防火墙
- [sdk_to_mcp](https://github.com/ros-claw/sdk_to_mcp) - SDK 到 MCP 生成器
- [mjlab-mcp-server](https://github.com/ros-claw/mjlab-mcp-server) - MuJoCo Lab MCP 服务器

---

## 引用

如果你在研究中使用 ROSClaw，请引用：

```bibtex
@software{rosclaw_moveit2_mcp,
  title = {ROSClaw-Native MoveIt2 MCP Server},
  author = {{ROSClaw Team}},
  year = {2025},
  url = {https://github.com/ros-claw/rosclaw-moveit2-mcp}
}
```

---

## 许可证

本项目采用 Apache License 2.0 许可证 - 详见 [LICENSE](LICENSE) 文件。

---

## 支持

- 📖 [官方文档](https://docs.rosclaw.org/moveit2-mcp)
- 🐛 [问题跟踪](https://github.com/ros-claw/rosclaw-moveit2-mcp/issues)
- 💬 [讨论区](https://github.com/ros-claw/rosclaw-moveit2-mcp/discussions)

---

<p align="center">
  <strong>ROSClaw - 具身智能操作系统</strong><br>
  <em>教导一次，任意实体运行。共享技能，重塑现实。</em>
</p>
