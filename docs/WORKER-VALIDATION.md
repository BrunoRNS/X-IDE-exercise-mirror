# Worker validation (Step 7)

Measured validation of the X-IDE submit worker, run on 2026-12-11 (UTC) from
`/save/X-IDE-exercise-mirror`. It records what was actually executed and measured.
Nothing here is an official OBI limit; the exercise limits in the importer remain
fictional preparation defaults.

## 1. Result in one paragraph

Both the originally requested image `luisotavio13/xide-submit:develop-58-1` and the
newly published `luisotavio13/xide-submit:develop-59-1` pass `--check-toolchains` and
complete real `/submit` requests end to end through the worker's WebSocket protocol.
The tests used a disposable protocol mock on a throwaway bridge network, with the
worker's own firewall enabled. No pre-existing container (`xide-ogro-*`,
`infra-mysql-1`) was contacted, attached to, stopped, or restarted. The 58-1 image is
14 commits behind the current develop head and returns the **old** result shape; 59-1
is the new head and returns per-subtask verdicts.

## 2. Image identity

| Field | develop-58-1 (requested) | develop-59-1 (new head, tested separately) |
| --- | --- | --- |
| RepoDigest | `luisotavio13/xide-submit@sha256:c9f8320d2c62f6b72de938309f6f8442e2d7edb9b82edf1caa40b36b0d2d3089` | `luisotavio13/xide-submit@sha256:c248e701fdb1ba949bf9b6c9d5f81a53c681931bec53cd8032c41833d0f7346b` |
| Image Id | `sha256:0632c7d9ccea8e2774042ededb80503b2e339cd0c637a40a1685b685d4798a00` | `sha256:eb658587c0106502cc6f7feb762ca83024648ad6368241b584a3c6b6ba7fe703` |
| `org.opencontainers.image.revision` | `2caa744c17108f31084d4b27b7f725b6e6968738` | `2d2601271049ebc4ad4681d81310ca9c0b5d2d37` |
| `org.opencontainers.image.version` | `develop-58-1` | `develop-59-1` |
| Created | 2026-12-09T22:03:16Z | 2026-12-11T02:09:51Z |
| Base | Ubuntu 24.04.5, OpenJDK 21.0.13.1 | same family |
| Size | 2,544,612,800 bytes | 2,544,617,427 bytes |

### Revision drift (required note)

The originally requested image was built from `2caa744c…`, **14 commits behind** the
develop head `2d2601271049…` (merge of PR #35). At the start of this work no newer
published tag existed for that head. While the work was running, the CD workflow
published **`develop-59-1`** at 2026-12-11T02:14:59Z (digest
`sha256:c248e701…`), plus the matching commit tag
`sha-2d2601271049ebc4ad4681d81310ca9c0b5d2d37-59-1`. Docker Hub was re-checked at
2026-12-11T02:16:30Z; `latest` and `sha-2d2601271049` (short form) still returned 404,
but `develop-59-1` returned 200.

I did not silently switch images. 58-1 remains the primary measured image; 59-1 was
pulled and tested as a clearly separate supplementary run because it carries the new
result contract.

## 3. Toolchain check

Command (exactly Step 7's command):

```sh
docker run --rm --entrypoint java luisotavio13/xide-submit:develop-58-1 \
  -jar /opt/xide/submit-all.jar --check-toolchains
```

Observed (tail; full log also lists the C/C++/C#/Go/Rust compiler validators and the
JS/Python interpreter validators):

```text
02:04:35.788 [main] INFO io.simpleide.language.config.LangSetup -- Language setup process finished.
toolchains: ok
```

Exit code `0`, wall clock **1.54 s** on the first (cold) run and **1.29 s** on a warm
rerun. The doc's claim that the toolchain check passed is confirmed.

`develop-59-1` has the same result: `toolchains: ok`, exit `0`, **12.34 s** on the
first run immediately after the pull (cold page cache) and **1.20 s** warm.

`--help` is **not** a supported flag. Passing it starts the normal worker and loops:

```text
INFO: Worker roles [all] connecting to wss://full-server:8443/ws/submit
WARNING: Unable to connect to the main server: Unable to resolve pinned server address full-server
```

That process was stopped (exit 143). There is no CLI help; the only recognized
argument is `--check-toolchains` (`App.isToolchainCheck`).

## 4. Submission protocol (discovered from the image)

The worker is an **outbound WebSocket client**, not an HTTP server. There is no REST
`POST /submit`. The default endpoint is `wss://full-server:8443/ws/submit`; TLS is
used only for `wss`, and the client pins the server address.

Frames are JSON:

```json
{"route":"/submit","payload":{...},"response":false,"requestId":"..."}
```

The server sends a request; the worker dispatches it and replies with `response:true`
and the same `requestId`. Routes registered by the worker: `/submit`, `/test`,
`/debug`, `/debug/control`, `/develop/ping`, `/sandbox/status`.

`SubmitRequest` (`org.xide.language.submit.SubmitRequest`):

```text
language, fileName, code, subtasks, timeoutMs, memoryMb
Subtask(timeoutMs, memoryMb, cases)
TestCase(input, expectedOutput)
```

Language ids in this build: `java`, `kotlin`, `groovy`, `javascript`, `python3`
(alias `python`), `c`, `cpp`, `csharp`, `go`, `rust`. Python is `python3` internally
but `Language.fromId` accepts `python`/`py`. Kotlin is script style (`.kts`,
top-level statements); Java is `Main.java` with `class Main`; C# follows Mono
`mcs`/`class Program`/`static void Main`.

Relevant configuration (environment, defaults):

```text
SUBMIT_SERVER_URL=wss://full-server:8443/ws/submit
SUBMIT_DEFAULT_TIMEOUT_MS=5000
SUBMIT_MAX_TIMEOUT_MS=60000
SUBMIT_COMPILE_TIMEOUT_MS=30000
SUBMIT_MEMORY_MB=256
SUBMIT_MAX_OUTPUT_BYTES=1048576
SUBMIT_QUEUE_CAPACITY=64
SUBMIT_REQUIRE_NSJAIL=true
SUBMIT_FIREWALL_ENABLED=true
SUBMIT_SANDBOX_UID/GID=65534
```

The default entrypoint (`/opt/xide/submit-entrypoint.sh`) first removes Docker's
`/proc` masks, then applies `/opt/xide/firewall.sh` (OUTPUT allowed only to the
server IP:port and Docker DNS), then starts the JAR. That needs
`CAP_NET_ADMIN` and `CAP_SYS_ADMIN` plus `seccomp=unconfined` and
`apparmor=unconfined`; a plain `docker run` cannot start it. These are the same
settings the pre-existing `xide-ogro-submit-1` uses (read-only inspect).

### Result shape: old vs new

`develop-58-1` (`javap`):

```text
SubmitResult(List<Boolean> subtasks, boolean passed)
```

Observed response:

```json
{"subtasks":[true],"passed":true}
```

`develop-59-1` (`javap`):

```text
SubmitResult(List<Boolean> subtasks, boolean passed,
             List<SubtaskResult> subtaskResults)
SubtaskResult(boolean passed, SubmissionVerdict verdict,
              Integer failedCase, String message)
SubmissionVerdict = ACCEPTED | WRONG_ANSWER | TIME_LIMIT_EXCEEDED |
                    RUNTIME_ERROR | COMPILATION_ERROR | OUTPUT_LIMIT_EXCEEDED
```

Observed responses:

```json
{"subtasks":[true],"passed":true,"subtaskResults":[{"passed":true,"verdict":"ACCEPTED","failedCase":null,"message":""}]}
{"subtasks":[false],"passed":false,"subtaskResults":[{"passed":false,"verdict":"WRONG_ANSWER","failedCase":1,"message":"Output did not match the expected result."}]}
{"subtasks":[false],"passed":false,"subtaskResults":[{"passed":false,"verdict":"TIME_LIMIT_EXCEEDED","failedCase":1,"message":"Subtask exceeded its 800 ms execution-time limit."}]}
```

**Incompatibility:** a client written for 58-1 sees only `subtasks`/`passed` and has no
verdict. A client written for the new contract gets `subtaskResults` from 59-1 but not
from 58-1.

**Still absent at the worker layer (59-1):** the observed payload has no top-level
`verdict`, `submissionId`, `codeReviewPassed`, or `codeReviewError`. The worker DTO has
no such fields. Those, if they exist, are added by the server layer, not by this worker
image.

## 5. Method

Because no server was reachable and the pre-existing `xide-ogro` server must not be
used without permission, I ran a **minimal disposable mock** of the server side of the
protocol:

- Throwaway bridge network `xide-validate-net` (or `xide-selftest-net-<pid>` for the
  reusable script); no host ports published.
- Mock container from the same image with `--entrypoint python3`, using the image's
  bundled `websockets` 10.4. It logs in, answers `/develop/ping`, sends the planned
  `/submit` or `/test` frame, and records the monotonic send/response times.
- Worker container runs the **real default entrypoint** with the firewall enabled,
  pointed at the mock's IP, e.g.:

```sh
docker run --rm --name xide-validate-worker \
  --network xide-validate-net \
  --cap-add NET_ADMIN --cap-add SYS_ADMIN \
  --security-opt seccomp=unconfined --security-opt apparmor=unconfined \
  -e SUBMIT_SERVER_URL=ws://172.28.0.10:8080/ws/submit \
  -e SUBMIT_SERVER_IP=172.28.0.10 -e SUBMIT_SERVER_PORT=8080 \
  -e SUBMIT_WORKER_TOKEN=validate-token \
  luisotavio13/xide-submit:develop-58-1
```

- The mock is not a real X-IDE server: it does not authenticate tokens, touch MySQL,
  or implement the classroom/UI path. This validates the worker protocol, sandbox,
  language execution, timeout enforcement, and result shape.

Timing method:

- **Request time**: mock monotonic send → matching `response:true` frame. Same host
  `CLOCK_MONOTONIC`, sub-millisecond resolution.
- **Execution time**: `/test` returns `TestResult.time` (seconds, from
  `ProcessOutcome.durationMs`). `/submit` does **not** return execution time in either
  image; this is the only worker-reported execution measurement.
- **Compile time**: observed at the process level on 58-1 by sampling the worker's
  `/proc` process tree every 2 ms (including per-thread `children` files, because Java
  spawns from a non-main thread). This includes the `nsjail` wrapper and has ±2 ms
  sampling error. Java has no separate compile phase in this build: it runs
  `java -jar /tmp/simpleide-resource-*.jar Main.java`, a combined compile+run per case.
- **Worker startup**: container `StartedAt` → mock's logged connection wall time.

## 6. Measurements

### 6.1 develop-58-1 — primary

Requested timeouts: Python/C++ `timeoutMs=2000`; Java `timeoutMs=3000`; timeout case
`timeoutMs=800`. All times in milliseconds.

| Scenario | Language / file | Cases | Req. timeout | Request (measured) | Exec (`/test`, measured) | Compile phase (process obs.; representative) | Returned result |
| --- | --- | ---: | ---: | ---: | ---: | ---: | --- |
| Python run | `python` / `main.py` | 1 | 2000 | 103.1 warm (241.5 cold) | 6–9 | n/a (no compiler) | output `5` |
| Python submit | `python` / `main.py` | 2 | 2000 | 74.5 warm (119.6 cold) | 6 | n/a | `passed:true` |
| C++ run | `cpp` / `main.cpp` | 1 | 2000 | 677.6 cold | 3 | 291.1 (nsjail; `g++` child 208.1) | output `5` |
| C++ submit 1 case | `cpp` / `main.cpp` | 1 | 2000 | 385.0 | 3 | 291.1 | `passed:true` |
| C++ submit 2 cases | `cpp` / `main.cpp` | 2 | 2000 | 368.3 | 3 | 300.8 | `passed:true` |
| C++ wrong answer | `cpp` / `main.cpp` | 1 (expected `6`) | 2000 | 314.2 | 3 | 300.8 | `passed:false` |
| C++ timeout | `cpp` / `main.cpp` | 1 (infinite loop) | 800 | 899.7 | 802.5 (killed) | 80.4 (warm) | `passed:false` |
| Java submit 1 case | `java` / `Main.java` | 1 | 3000 | 910.3 | 667 | combined `java -jar … Main.java` 898.2 | `passed:true` |
| Java submit 2 cases | `java` / `Main.java` | 2 | 3000 | 1819.2 | 667/case | 915.9 + 881.9 | `passed:true` |

Repeatability (reusable script, same image, after warm-up):

| Scenario | Request (measured) | Result |
| --- | ---: | --- |
| Python run | 146.8 | output `5`, `time` 0.006 |
| Python submit | 88.6 | `passed:true` |
| C++ submit | 536.3 | `passed:true` |
| C++ wrong answer | 327.9 | `passed:false` |
| C++ timeout 800 ms | 888.5 | `passed:false` |
| Java submit | 1692.2 | `passed:true` |

Interpretation, not extra measurements:

- Compile-phase figures come from the process-observation round for the same source
  and language; they are representative, not re-measured for every row.
- C++ compile dominates the compiled path (~0.29–0.30 s cold, ~0.08 s warm), execution
  is ~3–6 ms, and the rest is queue/file/process overhead.
- The 800 ms case was killed at **802.5 ms** of execution; total request 899.7 ms
  includes the warm compile. This confirms the timeout is enforced.
- Java pays ~0.88–0.92 s per case because the source-file wrapper compiles and runs in
  one JVM invocation; there is no separately measurable javac phase.
- Worker startup (container start → WebSocket connected) was **1.505 s**.

### 6.2 develop-59-1 — supplementary (new head)

First run immediately after pulling (cold page cache), same plan, so totals are not
directly comparable with the warm 58-1 rows.

| Scenario | Language / file | Cases | Req. timeout | Request (measured) | Exec (`/test`) | Verdict |
| --- | --- | ---: | ---: | ---: | ---: | --- |
| Python run | `python` / `main.py` | 1 | 2000 | 229.5 | 9 | output `5`, `time` 0.009 |
| Python submit | `python` / `main.py` | 2 | 2000 | 82.7 | — | `ACCEPTED` |
| C++ submit | `cpp` / `main.cpp` | 2 | 2000 | 823.9 | — | `ACCEPTED` |
| C++ wrong answer | `cpp` / `main.cpp` | 1 (expected `6`) | 2000 | 344.1 | — | `WRONG_ANSWER`, `failedCase:1` |
| C++ timeout | `cpp` / `main.cpp` | 1 (infinite loop) | 800 | 999.5 | — | `TIME_LIMIT_EXCEEDED`, `failedCase:1`, "exceeded its 800 ms execution-time limit" |
| Java submit | `java` / `Main.java` | 2 | 3000 | 2589.1 | — | `ACCEPTED` |

The reusable script asserts accept/reject per scenario: on 58-1 it checks
`passed:true`/`passed:false`; on 59-1 it checks the per-subtask `verdict`
(`ACCEPTED` vs non-`ACCEPTED`). Verification runs printed `PASS` for both images.

**Java timeout is marginal at 3000 ms.** A later 59-1 run of the same 2-case Java
submission under concurrent host load returned `TIME_LIMIT_EXCEEDED` on case 2
(request 3039.3 ms; subtask limit 3000 ms), where the earlier cold run took 2589.1 ms.
The reusable script therefore uses the worker default 5000 ms for Java. This is a
real observed limit sensitivity, not a script artifact; the 3000 ms row above remains
a genuine measurement of that run.

## 7. Limitations and non-claims

- **Not a real server test.** The mock is a protocol stub. It does not exercise the
  real WebSocket server, worker token validation, TLS pinning, MySQL, classroom
  accounting, queueing under load, or the UI. The pre-existing `xide-ogro` server was
  not used (no permission) and was not contacted.
- **TLS path not exercised.** Tests used plain `ws://` to a private bridge IP. The
  `wss://` + `SUBMIT_TLS_FINGERPRINT`/`SUBMIT_TLS_CERT` path was not run.
- **Compile/exec separation is partial.** Only C++ has a clean separate compile phase
  in this build. Python has no compiler; Java combines compile+run per case. `/submit`
  returns no execution time in either image, so execution numbers come from `/test`
  on the same worker and code. Process-observation numbers include nsjail setup and
  have ±2 ms sampling error.
- **Timings are host-specific** (this Docker host, warm/cold page cache noted). Do not
  present them as OBI limits or as guarantees for another machine.
- **Only three languages were submitted** (`python`, `cpp`, `java`). Kotlin
  (`.kts` script style), Groovy, JavaScript, C, C#, Go, and Rust were not exercised.
- **Verdict coverage is partial on 59-1**: ACCEPTED, WRONG_ANSWER and
  TIME_LIMIT_EXCEEDED were observed; RUNTIME_ERROR, COMPILATION_ERROR and
  OUTPUT_LIMIT_EXCEEDED were not.
- **Java timing is close to a 3000 ms limit on this host.** One 59-1 rerun under
  concurrent load hit `TIME_LIMIT_EXCEEDED` at a 3000 ms subtask limit. The measured
  2589 ms pass and the 3039 ms failure are both real; do not treat 3000 ms as a safe
  Java limit without headroom.
- **No top-level `verdict`/`submissionId`/code-review fields** were observed at the
  worker layer on 59-1; do not assume they are produced by the worker.

## 8. Exact commands and reproducibility

Toolchain check (either image):

```sh
docker run --rm --entrypoint java luisotavio13/xide-submit:develop-59-1 \
  -jar /opt/xide/submit-all.jar --check-toolchains
```

Full isolated end-to-end suite (creates and removes its own network/containers;
refuses to reuse existing names; leaves `xide-ogro-*`/`infra-*` alone):

```sh
# primary image
scripts/worker-selftest.sh

# new head
XIDE_SUBMIT_IMAGE=luisotavio13/xide-submit:develop-59-1 scripts/worker-selftest.sh
```

The script prints a measurement table and exits `0` only if every expected request got
a response and the accept/reject expectations hold. It needs the image to contain
Python 3 + `websockets` (both do), Docker with the capabilities listed above, and
`/tmp/opencode` writable.

Ad-hoc protocol inspection used commands like:

```sh
docker run --rm --entrypoint sh luisotavio13/xide-submit:develop-58-1 -c \
  'ls -la /opt/xide; cat /opt/xide/submit-entrypoint.sh; cat /opt/xide/firewall.sh'
docker run --rm --entrypoint sh luisotavio13/xide-submit:develop-58-1 -c \
  'jar tf /opt/xide/submit-all.jar | grep "org/xide"'
```

## 9. Safety and cleanup

- Only `docker pull`, `docker run --rm`, `docker network create/rm`, read-only
  `docker inspect`/`docker logs`/`docker top`, and `docker image inspect` were used.
- `xide-ogro-submit-1`, `xide-ogro-full-server-1`, `xide-ogro-mysql-1`, and
  `infra-mysql-1` remained running and unchanged throughout.
- All validation containers were `--rm` and named `xide-validate-*` or
  `xide-selftest-*`; the throwaway networks and temp files were removed after the
  runs. No host port was published.
