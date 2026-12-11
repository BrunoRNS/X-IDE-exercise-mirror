#!/usr/bin/env bash
# Isolated end-to-end self-test for the X-IDE submit worker image.
#
# It never touches pre-existing containers: everything it creates is named
# xide-selftest-<pid>-* and runs with --rm on a throwaway bridge network.
# The worker's own firewall stays enabled; only the mock's IP:port is allowed.
#
# Usage:
#   scripts/worker-selftest.sh
#   XIDE_SUBMIT_IMAGE=luisotavio13/xide-submit:develop-59-1 scripts/worker-selftest.sh
#
# The Java case uses the worker default 5000 ms. A 3000 ms limit was measured as
# marginal on a loaded host (the per-case `java -jar ... Main.java` wrapper can
# exceed it), which would make this script flaky for reasons unrelated to the image.
#
# Exit status: 0 only if every expected request received a response and the
# positive cases were accepted, the wrong-answer case was rejected and the
# timeout case was rejected.
set -euo pipefail

IMAGE="${XIDE_SUBMIT_IMAGE:-luisotavio13/xide-submit:develop-58-1}"
RUN_ID="$$"
NET="xide-selftest-net-${RUN_ID}"
MOCK="xide-selftest-mock-${RUN_ID}"
WORKER="xide-selftest-worker-${RUN_ID}"
MOCK_PORT="8080"
WAIT_SECONDS="${XIDE_SELFTEST_WAIT:-180}"

log() { printf '%s\n' "$*"; }
die() { printf 'worker-selftest: %s\n' "$*" >&2; exit 1; }

command -v docker >/dev/null 2>&1 || die "docker is not installed"
docker info >/dev/null 2>&1 || die "cannot talk to the Docker daemon"

# Never delete a container we did not create. If the name already exists, abort.
for name in "$MOCK" "$WORKER"; do
    if docker container inspect "$name" >/dev/null 2>&1; then
        die "refusing to reuse existing container $name"
    fi
done
if docker network inspect "$NET" >/dev/null 2>&1; then
    die "refusing to reuse existing network $NET"
fi

TMP="$(mktemp -d /tmp/opencode/worker-selftest.XXXXXX)" || die "cannot create temp dir"
cleanup() {
    docker rm -f "$WORKER" >/dev/null 2>&1 || true
    docker rm -f "$MOCK" >/dev/null 2>&1 || true
    docker network rm "$NET" >/dev/null 2>&1 || true
    rm -rf "$TMP"
}
trap cleanup EXIT INT TERM

if docker ps --format '{{.Names}}' | grep -Eq '^(xide-ogro-|infra-)'; then
    log "note: pre-existing xide-ogro-*/infra-* containers detected; they are not touched"
fi

if ! docker image inspect "$IMAGE" >/dev/null 2>&1; then
    log "pulling $IMAGE"
    docker pull "$IMAGE" >/dev/null
fi

cat >"$TMP/mock_worker.py" <<'PY'
import asyncio, json, os, sys, time, uuid
import websockets

PORT = int(os.environ.get("MOCK_PORT", "8080"))
with open(os.environ["MOCK_PLAN_FILE"], encoding="utf-8") as fh:
    PLAN = json.load(fh)
RESULTS = []

async def handler(ws, path):
    conn = uuid.uuid4().hex[:8]
    print(f"[mock] connected path={path} conn={conn} wall={time.time():.3f}", flush=True)
    inbox = asyncio.Queue()

    async def reader():
        async for raw in ws:
            try:
                msg = json.loads(raw)
            except Exception:
                continue
            print(f"[mock] recv {json.dumps(msg)[:280]}", flush=True)
            await inbox.put(msg)

    task = asyncio.create_task(reader())
    await asyncio.sleep(0.4)
    try:
        for index, step in enumerate(PLAN):
            route = "/submit" if step["kind"] == "submit" else "/test"
            rid = f"selftest-{conn}-{index}"
            t0 = time.monotonic()
            await ws.send(json.dumps({"route": route, "payload": step["payload"],
                                      "response": False, "requestId": rid}))
            print(f"[mock] SENT {route} label={step.get('label')} id={rid} "
                  f"wall={time.time():.3f}", flush=True)
            deadline = t0 + float(step.get("waitSec", 120))
            while True:
                left = deadline - time.monotonic()
                if left <= 0:
                    RESULTS.append({"label": step.get("label"), "error": "timeout"})
                    break
                msg = await asyncio.wait_for(inbox.get(), timeout=left)
                if msg.get("response") and msg.get("route") == route:
                    rtt = (time.monotonic() - t0) * 1000.0
                    RESULTS.append({"label": step.get("label"), "kind": step["kind"],
                                    "rtt_ms": round(rtt, 3), "response": msg.get("payload")})
                    print(f"[mock] RESPONSE {route} label={step.get('label')} "
                          f"rtt_ms={rtt:.3f} payload={json.dumps(msg.get('payload'))}", flush=True)
                    break
                if msg.get("route") == "/develop/ping" and not msg.get("response"):
                    await ws.send(json.dumps({"route": "/develop/ping", "payload": "pong",
                                              "response": True, "requestId": msg.get("requestId")}))
    finally:
        print("[mock] SUMMARY " + json.dumps({"results": RESULTS}), flush=True)
        task.cancel()
        await asyncio.sleep(0.2)
        try:
            await ws.close()
        except Exception:
            pass
        asyncio.get_event_loop().call_later(0.5, lambda: sys.exit(0))

async def main():
    print(f"[mock] listening on 0.0.0.0:{PORT}", flush=True)
    async with websockets.serve(handler, "0.0.0.0", PORT, max_size=8 * 1024 * 1024):
        await asyncio.sleep(240)

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except (KeyboardInterrupt, SystemExit):
        pass
PY

cat >"$TMP/plan.json" <<'JSON'
[
  {"kind":"test","label":"python-sum-test","waitSec":90,
   "payload":{"language":"python","fileName":"main.py",
     "code":"a,b=map(int,input().split())\nprint(a+b)\n","input":"2 3\n",
     "timeoutMs":2000,"memoryMb":256}},
  {"kind":"submit","label":"python-sum-submit","waitSec":90,
   "payload":{"language":"python","fileName":"main.py",
     "code":"a,b=map(int,input().split())\nprint(a+b)\n",
     "subtasks":[{"timeoutMs":2000,"memoryMb":256,"cases":[
       {"input":"2 3\n","expectedOutput":"5\n"},
       {"input":"40 2\n","expectedOutput":"42\n"}]}],
     "timeoutMs":2000,"memoryMb":256}},
  {"kind":"submit","label":"cpp-sum-submit","waitSec":120,
   "payload":{"language":"cpp","fileName":"main.cpp",
     "code":"#include <iostream>\nint main(){long long a,b; if(!(std::cin>>a>>b)) return 0; std::cout<<(a+b)<<\"\\n\";}\n",
     "subtasks":[{"timeoutMs":2000,"memoryMb":256,"cases":[
       {"input":"2 3\n","expectedOutput":"5\n"},
       {"input":"40 2\n","expectedOutput":"42\n"}]}],
     "timeoutMs":2000,"memoryMb":256}},
  {"kind":"submit","label":"cpp-wrong-answer","waitSec":120,
   "payload":{"language":"cpp","fileName":"main.cpp",
     "code":"#include <iostream>\nint main(){long long a,b; if(!(std::cin>>a>>b)) return 0; std::cout<<(a+b)<<\"\\n\";}\n",
     "subtasks":[{"timeoutMs":2000,"memoryMb":256,"cases":[
       {"input":"2 3\n","expectedOutput":"6\n"}]}],
     "timeoutMs":2000,"memoryMb":256}},
  {"kind":"submit","label":"cpp-timeout-800ms","waitSec":120,
   "payload":{"language":"cpp","fileName":"main.cpp",
     "code":"int main(){for(;;){}}\n",
     "subtasks":[{"timeoutMs":800,"memoryMb":256,"cases":[
       {"input":"","expectedOutput":""}]}],
     "timeoutMs":800,"memoryMb":256}},
  {"kind":"submit","label":"java-sum-submit","waitSec":150,
   "payload":{"language":"java","fileName":"Main.java",
     "code":"import java.util.Scanner;\npublic class Main{public static void main(String[] a){Scanner s=new Scanner(System.in);long x=s.nextLong(),y=s.nextLong();System.out.println(x+y);}}\n",
     "subtasks":[{"timeoutMs":5000,"memoryMb":256,"cases":[
       {"input":"2 3\n","expectedOutput":"5\n"},
       {"input":"40 2\n","expectedOutput":"42\n"}]}],
     "timeoutMs":5000,"memoryMb":256}}
]
JSON

docker network create --driver bridge "$NET" >/dev/null
docker run --rm -d --name "$MOCK" --network "$NET" \
    -v "$TMP/mock_worker.py:/mock_worker.py:ro" -v "$TMP/plan.json:/plan.json:ro" \
    -e MOCK_PLAN_FILE=/plan.json -e MOCK_PORT="$MOCK_PORT" \
    --entrypoint python3 "$IMAGE" /mock_worker.py >/dev/null

MOCK_IP="$(docker inspect -f '{{range .NetworkSettings.Networks}}{{.IPAddress}}{{end}}' "$MOCK")"
[ -n "$MOCK_IP" ] || die "could not determine the mock container IP"
log "mock container IP: $MOCK_IP"
for _ in $(seq 1 100); do
    if docker logs "$MOCK" 2>&1 | grep -q 'listening'; then break; fi
    sleep 0.2
done
docker logs "$MOCK" 2>&1 | grep -q 'listening' || die "mock did not start"

docker run --rm -d --name "$WORKER" --network "$NET" \
    --cap-add NET_ADMIN --cap-add SYS_ADMIN \
    --security-opt seccomp=unconfined --security-opt apparmor=unconfined \
    -e SUBMIT_SERVER_URL="ws://$MOCK_IP:$MOCK_PORT/ws/submit" \
    -e SUBMIT_SERVER_IP="$MOCK_IP" -e SUBMIT_SERVER_PORT="$MOCK_PORT" \
    -e SUBMIT_WORKER_TOKEN=selftest-token \
    -e SUBMIT_FIREWALL_ENABLED=true \
    "$IMAGE" >/dev/null

ok=0
for _ in $(seq 1 $((WAIT_SECONDS * 2))); do
    if docker logs "$MOCK" 2>&1 | grep -q '\[mock\] SUMMARY'; then ok=1; break; fi
    sleep 0.5
done
docker logs "$MOCK" >"$TMP/mock.log" 2>&1 || true
docker logs "$WORKER" >"$TMP/worker.log" 2>&1 || true
docker rm -f "$WORKER" >/dev/null 2>&1 || true
docker rm -f "$MOCK" >/dev/null 2>&1 || true
[ "$ok" = "1" ] || die "timed out waiting for the mock summary (logs in $TMP)"

grep -E 'RESPONSE|SUMMARY' "$TMP/mock.log"
grep -E 'firewall|Connected to the main server' "$TMP/worker.log" || true

python3 - "$TMP/mock.log" <<'PY'
import json, re, sys
text = open(sys.argv[1], encoding="utf-8").read()
match = re.search(r"\[mock\] SUMMARY (\{.*\})", text)
if not match:
    print("FAIL: no summary")
    raise SystemExit(1)
results = json.loads(match.group(1))["results"]
by_label = {r.get("label"): r for r in results}
problems = []
for label, r in by_label.items():
    if "error" in r or r.get("rtt_ms") is None:
        problems.append(f"{label}: no response")
expected = ["python-sum-test", "python-sum-submit", "cpp-sum-submit",
            "cpp-wrong-answer", "cpp-timeout-800ms", "java-sum-submit"]
for label in expected:
    if label not in by_label:
        problems.append(f"{label}: missing result")
def subtask_verdicts(r):
    payload = r.get("response") or {}
    return [sr.get("verdict") for sr in (payload.get("subtaskResults") or [])
            if sr.get("verdict")]
def accepted(r):
    payload = r.get("response") or {}
    if payload.get("verdict"):
        return payload["verdict"] == "ACCEPTED"
    verdicts = subtask_verdicts(r)
    if verdicts:
        return all(v == "ACCEPTED" for v in verdicts)
    return payload.get("passed") is True
def rejected(r):
    payload = r.get("response") or {}
    if payload.get("verdict"):
        return payload["verdict"] != "ACCEPTED"
    verdicts = subtask_verdicts(r)
    if verdicts:
        return any(v != "ACCEPTED" for v in verdicts)
    return payload.get("passed") is False
for label in ["python-sum-submit", "cpp-sum-submit", "java-sum-submit"]:
    r = by_label.get(label)
    if r and not accepted(r):
        problems.append(f"{label}: expected accepted")
for label in ["cpp-wrong-answer", "cpp-timeout-800ms"]:
    r = by_label.get(label)
    if r and not rejected(r):
        problems.append(f"{label}: expected rejected")
print("\nMEASUREMENTS")
print(f"{'label':22} {'kind':7} {'rtt_ms':>10}  response")
for r in results:
    print(f"{str(r.get('label')):22} {str(r.get('kind')):7} "
          f"{r.get('rtt_ms', float('nan')):>10}  {json.dumps(r.get('response'))}")
print("\nverdicts:", {r.get("label"): subtask_verdicts(r) for r in results
                      if subtask_verdicts(r)})
if problems:
    print("\nFAIL")
    for p in problems:
        print(" -", p)
    raise SystemExit(1)
print("\nPASS: all expected responses received; accept/reject as expected")
PY
