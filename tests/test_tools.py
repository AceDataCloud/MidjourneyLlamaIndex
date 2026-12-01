import runpy
import socket
from pathlib import Path

import httpx
import pytest

from llama_index.tools.midjourney_acedatacloud import MidjourneyToolSpec

BASE_URL = "https://api.acedata.cloud"
SUBMIT = "/midjourney/imagine"
RETRIEVE = "/midjourney/tasks"
TASK = "existing-task-id"
URL = "https://example.test/grid.png"


@pytest.fixture(autouse=True)
def forbid_socket(monkeypatch):
    def deny(*args, **kwargs):
        raise AssertionError("Unexpected network access")

    monkeypatch.setattr(socket, "getaddrinfo", deny)
    monkeypatch.setattr(socket.socket, "connect", deny)


@pytest.fixture
async def spec():
    tool_spec = MidjourneyToolSpec(api_token="fixture-application-key")
    yield tool_spec
    tool_spec.close()
    await tool_spec.aclose()


async def test_offline_consumer():
    await runpy.run_path(str(Path(__file__).resolve().parents[1] / "examples" / "offline.py"))["main"]()


def test_application_key_validation(monkeypatch):
    monkeypatch.setenv("ACEDATACLOUD_API_TOKEN", "")
    with pytest.raises(ValueError, match="ACEDATACLOUD_API_TOKEN"):
        MidjourneyToolSpec()
    with pytest.raises(ValueError, match="raw application API key"):
        MidjourneyToolSpec(api_token="Bearer fixture-key")


@pytest.mark.parametrize(
    ("payload", "status"),
    [
        ({}, "not_found"),
        ({"id": TASK, "response": None}, "pending"),
        ({"id": TASK, "response": {"state": "failed", "error": {"code": "bad_request"}}}, "failed"),
    ],
)
def test_task_status(spec, respx_mock, payload, status):
    respx_mock.post(BASE_URL + RETRIEVE).mock(return_value=httpx.Response(200, json=payload))
    result = spec.midjourney_get_task(TASK)
    assert result["status"] == status
    assert result["media_urls"] == []


def test_rejects_mismatched_task_id(spec, respx_mock):
    respx_mock.post(BASE_URL + RETRIEVE).mock(return_value=httpx.Response(200, json={"id": "different-task-id"}))
    with pytest.raises(ValueError, match="ID differs"):
        spec.midjourney_get_task(TASK)


async def test_async_submit_is_once(spec, respx_mock):
    endpoint = respx_mock.post(BASE_URL + SUBMIT).mock(return_value=httpx.Response(202, json={"task_id": TASK}))
    assert (await spec.amidjourney_generate_image(prompt="A paper lantern over a quiet lake", version="8.1"))[
        "task_id"
    ] == TASK
    assert endpoint.call_count == 1


def test_submit_without_task_id_has_unknown_outcome(spec, respx_mock):
    endpoint = respx_mock.post(BASE_URL + SUBMIT).mock(return_value=httpx.Response(202, json={}))
    with pytest.raises(RuntimeError, match="Inspect request history"):
        spec.midjourney_generate_image(prompt="A paper lantern over a quiet lake", version="8.1")
    assert endpoint.call_count == 1


def test_partial_preview_stays_pending(spec, respx_mock):
    endpoint = respx_mock.post(BASE_URL + RETRIEVE).mock(
        return_value=httpx.Response(
            200, json={"id": TASK, "response": {"task_id": TASK, "success": True, "progress": 60, "image_url": URL}}
        )
    )
    assert spec.midjourney_get_task(TASK)["media_urls"] == []
    assert endpoint.call_count == 1
    with pytest.raises(ValueError, match="V8.1"):
        spec.midjourney_generate_image("A lake", version="8.1", mode="turbo")


def test_unfinished_record_with_complete_preview_stays_pending(spec, respx_mock):
    row = {"id": TASK, "finished_at": None, "response": {"state": "succeeded", "image_url": URL}}
    endpoint = respx_mock.post(BASE_URL + RETRIEVE).mock(return_value=httpx.Response(200, json=row))
    assert spec.midjourney_get_task(TASK) == {"task_id": TASK, "status": "pending", "media_urls": []}
    assert endpoint.call_count == 1


def test_service_access_denial_is_returned_without_retry(spec, respx_mock):
    endpoint = respx_mock.post(BASE_URL + SUBMIT).mock(return_value=httpx.Response(403, json={"error": "denied"}))
    with pytest.raises(httpx.HTTPStatusError) as raised:
        spec.midjourney_generate_image("A lake", version="8.1")
    assert raised.value.response.status_code == 403
    assert endpoint.call_count == 1


async def test_native_tool_schemas():
    tool_spec = MidjourneyToolSpec(api_token="fixture-application-key")
    try:
        tools = tool_spec.to_tool_list()
        assert len(tools) == len(tool_spec.spec_functions)
        for tool in tools:
            schema = tool.metadata.get_parameters_dict()
            assert schema["properties"]
            assert not ({"api_token", "api_key", "token"} & schema["properties"].keys())
    finally:
        tool_spec.close()
        await tool_spec.aclose()
