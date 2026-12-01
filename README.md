# Midjourney for LlamaIndex

Submit a Midjourney Imagine text-to-image job and retrieve the finished image URLs. [简体中文](readme/README_zh_Hans.md)

This ToolSpec requires an Ace Data Cloud application with existing Midjourney API access. Each request uses that application’s key and follows Ace Data Cloud’s service authorization.

Install the standalone wheel from the [GitHub release](https://github.com/AceDataCloud/MidjourneyLlamaIndex/releases/tag/v0.1.0).

```sh
python -m pip install "https://github.com/AceDataCloud/MidjourneyLlamaIndex/releases/download/v0.1.0/llama_index_tools_midjourney_acedatacloud-0.1.0-py3-none-any.whl"
```

Copy your application API key from the [Applications console](https://platform.acedata.cloud/console/applications).
Set `ACEDATACLOUD_API_TOKEN` and allow /midjourney/imagine and /midjourney/tasks if the key restricts **Allowed APIs**.

```python
from llama_index.tools.midjourney_acedatacloud import MidjourneyToolSpec

spec = MidjourneyToolSpec()
tools = {tool.metadata.name: tool for tool in spec.to_tool_list()}
result = tools["midjourney_generate_image"].call(prompt="A paper lantern over a quiet lake", version="8.1")
print(result.raw_output)
spec.close()
```

The request can consume credits. Save the returned `task_id` and call `midjourney_get_task` with that ID. Read URLs after the task succeeds. Check application history if the submission outcome is uncertain. If the API returns 403, confirm that the application already has Midjourney access and that the operation is allowed.
The corresponding `acall` methods support async LlamaIndex agents. Close the async client with `await spec.aclose()`.

[API definitions](https://platform.acedata.cloud/api/v1/services/midjourney/?lang=en) · [Offline consumer example](examples/offline.py)
