# LlamaIndex Midjourney 工具

提交 Midjourney Imagine 文生图任务并获取已完成的图像地址。 [English](../README.md)

这是面向有 Midjourney 服务权限账号的私有预览。从源码目录运行 `python -m pip install .`。
在[应用控制台](https://platform.acedata.cloud/console/applications)复制应用 API Key 并设置 `ACEDATACLOUD_API_TOKEN`。
如 API Key 限制调用范围，请勾选 /midjourney/imagine and /midjourney/tasks。

通过 `from llama_index.tools.midjourney_acedatacloud import MidjourneyToolSpec` 导入。
实例化后调用 `to_tool_list()` 注册到 LlamaIndex，再使用 `midjourney_generate_image`。
调用可能消耗积分。运行示例见[英文说明](../README.md)和[离线脚本](../examples/offline.py)。
