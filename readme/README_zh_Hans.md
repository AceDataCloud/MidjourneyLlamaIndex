# LlamaIndex Midjourney 工具

提交 Midjourney Imagine 文生图任务并获取已完成的图像地址。 [English](../README.md)

使用本工具需要已经获准调用 Midjourney API 的 Ace Data Cloud 应用。每次请求使用对应应用的密钥，由 Ace Data Cloud 检查服务权限。

从 [GitHub Release](https://github.com/AceDataCloud/MidjourneyLlamaIndex/releases/tag/v0.1.0) 安装独立 wheel。

```sh
python -m pip install "https://github.com/AceDataCloud/MidjourneyLlamaIndex/releases/download/v0.1.0/llama_index_tools_midjourney_acedatacloud-0.1.0-py3-none-any.whl"
```

在[应用控制台](https://platform.acedata.cloud/console/applications)复制应用 API Key 并设置 `ACEDATACLOUD_API_TOKEN`。
如 API Key 限制调用范围，请勾选 `/midjourney/imagine` 和 `/midjourney/tasks`。[API 定义](https://platform.acedata.cloud/api/v1/services/midjourney/?lang=en)

通过 `from llama_index.tools.midjourney_acedatacloud import MidjourneyToolSpec` 导入。
实例化后调用 `to_tool_list()` 注册到 LlamaIndex，再使用 `midjourney_generate_image`。
调用可能消耗积分。请保存原 `task_id`，通过 `midjourney_get_task` 查询终态。若返回 403，先核对应用已有服务权限与 Allowed APIs。运行示例见[英文说明](../README.md)和[离线脚本](../examples/offline.py)。
