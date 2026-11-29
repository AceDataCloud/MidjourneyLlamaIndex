# Midjourney for LlamaIndex

Submit a Midjourney Imagine text-to-image job and retrieve the finished image URLs. [简体中文](readme/README_zh_Hans.md)

Install this package from the checked-out source with `python -m pip install .`.
The [releases page](https://github.com/AceDataCloud/MidjourneyLlamaIndex/releases) hosts built distributions when available.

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

The request can consume credits. Save the returned `task_id` and call `midjourney_get_task` with that ID. Read URLs after the task succeeds. Check application history if the submission outcome is uncertain.
The corresponding `acall` methods support async LlamaIndex agents. Close the async client with `await spec.aclose()`.

[API guide](https://docs.acedata.cloud/en/guides/midjourney/midjourney_imagine) · [Offline consumer example](examples/offline.py)
