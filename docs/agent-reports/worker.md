# Worker agent report

Scope: Step 7 of `SOFTWARE-ENGINEERING-NEXT-STEPS.md` — measured end-to-end validation of
the Docker Hub worker image `luisotavio13/xide-submit:develop-58-1`, without touching the
pre-existing `xide-ogro-*` / `infra-mysql-1` containers. Writes limited to
`docs/WORKER-VALIDATION.md`, `scripts/worker-selftest.sh`, this file, and /tmp/opencode.

## 02:04 UTC — session start

- Read `SOFTWARE-ENGINEERING-NEXT-STEPS.md` (Step 7, lines 156-166) and `docs/agent-reports/PLAN.md`.
- Environment: Docker 29.10.1. Pre-existing containers observed and left alone:
  - `xide-ogro-submit-1` (`xide-worker:all`, healthy)
  - `xide-ogro-full-server-1` (`xide-server:local`)
  - `xide-ogro-mysql-1` (`xide-database:local`, healthy)
  - `infra-mysql-1` (`xide-database:local`, healthy)
- Started `docker pull luisotavio13/xide-submit:develop-58-1` in the background.
- No prior `docs/agent-reports/*.md` other than `PLAN.md`.

## 02:07 UTC — image + toolchains

- Pull completed: already present/up to date.
- Digest `luisotavio13/xide-submit@sha256:c9f8320d2c62f6b72de938309f6f8442e2d7edb9b82edf1caa40b36b0d2d3089`,
  image Id `sha256:0632c7d9ccea8e2774042ededb80503b2e339cd0c637a40a1685b685d4798a00`,
  label `org.opencontainers.image.revision=2caa744c17108f31084d4b27b7f725b6e6968738`, version `develop-58-1`.
- `--check-toolchains`: `toolchains: ok`, exit 0, wall 1.54 s.
- `--help` is **not** a flag: it starts the worker and loops on
  `Unable to resolve pinned server address full-server` (stopped; exit 143).

## 02:12 UTC — protocol discovery

- Decompiled the JAR with CFR. The worker is an outbound WebSocket **client**
  (`wss://full-server:8443/ws/submit`), not a REST server. Frames are
  `{route,payload,response,requestId}`; routes include `/submit`, `/test`,
  `/debug`, `/develop/ping`, `/sandbox/status`.
- `SubmitRequest(language,fileName,code,subtasks,timeoutMs,memoryMb)`;
  `Subtask(timeoutMs,memoryMb,cases)`; `TestCase(input,expectedOutput)`.
- **This image's `SubmitResult` is only `(List<Boolean> subtasks, boolean passed)`** —
  no `verdict`, `subtaskResults`, `submissionId`, or code review. That is the old
  contract; the announced develop head `2d26012` changed the shape.
- `/test` returns `TestResult(output, time(seconds), timeout, compileError)`, so it
  exposes a measured execution time; `/submit` discards `ProcessOutcome.durationMs`.
- Runtime privileges needed (from read-only inspect of `xide-ogro-submit-1`):
  `CAP_NET_ADMIN`, `CAP_SYS_ADMIN`, `seccomp=unconfined`, `apparmor=unconfined`.
- Image has Python 3.12 + `websockets` 10.4, so a disposable protocol mock is feasible.
- Created isolated network `xide-validate-net` (172.28.0.0/24). No pre-existing
  container touched.

## 02:17 UTC — first end-to-end submissions (develop-58-1)

- Ran a disposable Python `websockets` mock on `xide-validate-net`; the worker
  connected over plain `ws://172.28.0.10:8080/ws/submit` with the real firewall
  enabled (`OUTPUT allows only 172.28.0.10:8080 and 127.0.0.11:53`).
- Python sum: `/test` rtt 241.5 ms, exec 6 ms; `/submit` rtt 119.6 ms,
  `{"subtasks":[true],"passed":true}`.
- C++/Java round: cpp `/submit` 350.8 ms passed; wrong answer 314.2 ms
  `passed:false`; cpp timeout 800 ms returned in 889.7 ms `passed:false`;
  java `/submit` (2 cases) 1645.0 ms passed.
- Process-level observation: g++ compile nsjail 291–301 ms, exec 1–6 ms/case;
  Java runs `java -jar simpleide-resource.jar Main.java` (combined compile+run)
  ~880–916 ms per case, no separate javac phase.
- Worker startup (container start → WebSocket connected) measured 1.505 s.
- Docker Hub re-check at 02:16:30Z: **new tag `develop-59-1` appeared**
  (digest `sha256:c248e701…`, published 02:14:59Z) for head `2d26012…`.
  Not switching silently: will pull and test it as a separate, labelled run.

## 02:20 UTC — develop-59-1 (new head) tested

- Pulled `develop-59-1`: digest
  `sha256:c248e701fdb1ba949bf9b6c9d5f81a53c681931bec53cd8032c41833d0f7346b`,
  Id `sha256:eb658587c0106502cc6f7feb762ca83024648ad6368241b584a3c6b6ba7fe703`,
  revision `2d2601271049ebc4ad4681d81310ca9c0b5d2d37`.
- `--check-toolchains`: `toolchains: ok`, exit 0, 12.34 s cold / 1.20 s warm.
- `javap`: new `SubmissionVerdict` and `SubtaskResult`; `SubmitResult` adds
  `subtaskResults`. No top-level `verdict`, `submissionId`, or code-review field in
  the worker DTO.
- E2E (same mock/firewall method): python 82.7 ms `ACCEPTED`; cpp 823.9 ms
  `ACCEPTED`; wrong answer 344.1 ms `WRONG_ANSWER` (failedCase 1); timeout 800 ms
  999.5 ms `TIME_LIMIT_EXCEEDED`; java 2589.1 ms `ACCEPTED` (cold run).
- Reusable `scripts/worker-selftest.sh` written and run against **both** images; both
  printed `PASS`.

## 02:24 UTC — docs and cleanup

- Wrote `docs/WORKER-VALIDATION.md` (identity, revision drift, protocol, method,
  measurements for both images, old/new result incompatibility, limitations).
- Wrote `scripts/worker-selftest.sh` (unique names, `--rm`, own network, refuses to
  reuse names, never references `xide-ogro-*`/`infra-*`).
- Removed the throwaway network and temp files; no validation containers remain.
- Pre-existing containers still up and unchanged.

## 02:26 UTC — harness tightened after a real flake

- Upgraded `scripts/worker-selftest.sh` so on the new image it asserts the per-subtask
  `verdict` (`subtaskResults[].verdict`), not just `passed`. Re-ran both images: 58-1
  `PASS` (empty verdict map, `passed` path) and 59-1 `PASS`.
- One 59-1 Java run at a 3000 ms subtask limit returned `TIME_LIMIT_EXCEEDED` on case 2
  (request 3039.3 ms) under concurrent host load; an earlier run took 2589.1 ms and
  passed. Recorded as a real marginal-limit observation; the harness now uses the
  worker default 5000 ms for Java.
- Re-verified no validation containers/networks remain and the pre-existing
  `xide-ogro-*`/`infra-mysql-1` containers are still up.

Status: done
