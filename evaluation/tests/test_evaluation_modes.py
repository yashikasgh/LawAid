from evaluation.run_evaluation import BenchmarkLLMClient


class FakeClient:
    active_provider_info = {"provider": "test-provider", "model": "test-model"}
    last_execution_trace = [{"provider": "test-provider", "status": "success", "latency_ms": 4}]

    def generate(self, prompt, max_tokens=None, **kwargs):
        return "live-response"


def test_live_mode_calls_provider_and_exposes_trace():
    client = BenchmarkLLMClient(FakeClient(), mode="live")
    assert client.generate("prompt") == "live-response"
    assert client.active_provider_info["mode"] == "live"
    assert client.provider_trace[0]["status"] == "success"


def test_offline_mode_marks_deterministic_baseline():
    client = BenchmarkLLMClient(FakeClient(), mode="offline")
    client._offline_evaluate = lambda prompt: "offline-response"
    assert client.generate("prompt") == "offline-response"
    assert client.active_provider_info["mode"] == "offline_deterministic_baseline"
    assert client.provider_trace == []
