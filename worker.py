"""Vast.ai serverless PyWorker for the autoyt.ai cloud render.

Vast's start-server script clones this repository on every worker and runs `python -m worker`. This file only connects Vast's
router to the render server that the worker image starts on 127.0.0.1:18000 (no render code, no keys: those are not here).

- One route, /render: one part of a video per request, one part at a time per worker (allow_parallel_requests=False). A busy
  worker answers 429 within max_queue_time, so Vast's client sends the part to another worker instead of waiting in line.
- Workload: a part counts 100. The benchmark is the 1-minute test part baked into the image (1080p footage + titles), which also
  counts 100, so the speed Vast measures is a real part's: with the 3-second part Vast measured ~50 units/s for ~3.8 real, thought a
  part took 2 s and queued a whole video on one worker instead of spreading it (2026-11-29).
- Ready when the render server logs RENDER_SERVER_READY; RENDER_SERVER_FATAL marks the worker broken (Vast restarts it).
"""
from vastai import BenchmarkConfig, HandlerConfig, LogActionConfig, Worker, WorkerConfig

PART_WORKLOAD = 100.0
BENCH_WORKLOAD = 15.0


def workload(payload: dict) -> float:
    """the 3-second benchmark counts 15; a 1-minute test part (/selftest) and a real part count 100"""
    if isinstance(payload, dict) and payload.get("bench") and int(payload.get("seconds") or 3) < 60:
        return BENCH_WORKLOAD
    return PART_WORKLOAD


worker_config = WorkerConfig(
    model_server_url="http://127.0.0.1",
    model_server_port=18000,
    model_log_file="/var/log/render/server.log",
    model_healthcheck_url="/health",
    handlers=[
        HandlerConfig(
            route="/render",
            allow_parallel_requests=False,
            max_queue_time=10.0,
            workload_calculator=workload,
            benchmark_config=BenchmarkConfig(
                generator=lambda: {"bench": True, "seconds": 60},
                runs=1,
                concurrency=1,
                do_warmup=False,
            ),
        )
    ],
    log_action_config=LogActionConfig(
        on_load=["RENDER_SERVER_READY"],
        on_error=["RENDER_SERVER_FATAL", "Traceback (most recent call last):"],
        on_info=["RENDER_INFO"],
    ),
)

if __name__ == "__main__":
    Worker(worker_config).run()
