"""Bind a local Codex review to its actual delegated session and unchanged files.

Stdlib only. The caller still checks whether tests and reasoning are adequate.
Nothing here can prevent a host from ignoring a skill or editing its own logs.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import secrets
import sys
from datetime import datetime, timezone
from decimal import Decimal, DecimalException, Inexact, localcontext

PASS, FAIL, UNKNOWN = "通过", "未通过", "尚未验证"


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def output(data, validated_report=None):
    body = json.dumps(data, ensure_ascii=False, indent=2)
    if validated_report is not None:
        # Preserve the signed JSON number tokens without a second conversion to float.
        body = body[:-1].rstrip() + ',\n  "report": ' + report_json(validated_report) + '\n}'
    print(body)


def utc(value):
    return datetime.fromisoformat(value.replace("Z", "+00:00")).astimezone(timezone.utc)


def thread_id(value):
    require(re.fullmatch(r"[0-9a-fA-F]{8}(?:-[0-9a-fA-F]{4}){3}-[0-9a-fA-F]{12}", value or ""),
            "无法确定真实 Codex 线程 ID")
    return value


def digest(file):
    h = hashlib.sha256()
    with file.open("rb") as stream:
        for block in iter(lambda: stream.read(1048576), b""):
            h.update(block)
    return h.hexdigest()


def snapshot(paths):
    result = {}
    for name in paths:
        root = Path(name)
        require(root.exists() and not root.is_symlink(), f"路径不存在或为链接 {root}")
        entries = root.rglob("*") if root.is_dir() else [root]
        count = 0
        for file in entries:
            require(not file.is_symlink() and not getattr(file, "is_junction", lambda: False)(),
                    f"请明确指定链接的实际目标 {file}")
            if file.is_dir():
                continue
            require(file.is_file(), f"无法核对 {file}")
            result[str(file.resolve())] = digest(file)
            count += 1
        require(count, f"没有可验文件 {root}")
    return result


def version(data):
    raw = json.dumps(data, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(raw.encode()).hexdigest()


def freeze(args):
    owner = thread_id(os.environ.get("CODEX_THREAD_ID"))
    dest = args.directory.resolve()
    spec = Path(args.spec).resolve(strict=True)
    require(spec.is_file() and spec.read_text(encoding="utf-8-sig").strip(), "需要非空 UTF-8 验收依据")
    weights = args.weights
    require(min(weights) > 0 and sum(weights) == 100, "五项正权重合计须为 100")
    paths = [str(Path(f).resolve(strict=True)) for f in args.files]
    require(all(Path(f) not in dest.parents for f in paths), "验收目录应放在交付物之外")
    data = dict(owner=owner, task="qa_" + secrets.token_hex(6),
                created=datetime.now(timezone.utc).isoformat(), spec=str(spec),
                weights=weights, files=paths, hashes=snapshot([str(spec)] + paths))
    data["version"] = version(data)
    dest.mkdir(parents=True, exist_ok=False)
    file = dest/"case.json"
    file.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    output(dict(case=str(file), task=data["task"], version=data["version"], owner=owner))


def load_case(directory):
    data = json.loads((directory/"case.json").read_text(encoding="utf-8"))
    stamp = data.pop("version")
    require(stamp == version(data), "冻结单已变更")
    data["version"] = stamp
    require(thread_id(os.environ.get("CODEX_THREAD_ID")) == data["owner"], "必须由发起冻结的主线程核验")
    require(data["hashes"] == snapshot([data["spec"]] + data["files"]), "标准、输入或交付件已变化，请重新冻结和复验")
    return data


def records(tid, selectors):
    # Only open the two named threads. Never dump prompts, private reasoning or whole events.
    home = Path(os.environ.get("CODEX_HOME") or Path.home()/".codex")/"sessions"
    logs = sorted(home.glob("????/??/??/rollout-*" + thread_id(tid) + "*.jsonl"))
    require(logs, f"本机未找到线程 {tid} 的可读记录")
    for file in logs:
        with file.open("rb") as stream:
            first = json.loads(stream.readline())
            meta = first["payload"]
            if first["type"] != "session_meta" or meta.get("id") != tid:
                continue
            yield "meta", meta, meta["timestamp"]
            for line in stream:
                if not any(s in line for s in selectors):
                    continue
                ev = json.loads(line)
                item = ev.get("payload")
                if ev.get("type") in ("response_item", "event_msg") and isinstance(item, dict):
                    yield item.get("type"), item, ev.get("timestamp")


def text_of(message):
    return "".join(item.get("text", "") for item in message.get("content", []) if isinstance(item, dict))


def report_json(raw):
    raw = raw.strip()
    if raw.startswith("```") and raw.endswith("```"):
        raw = raw.split("\n", 1)[-1][:-3].strip()
    return raw


def parse_report(raw):
    def unique(pairs):
        obj = dict(pairs)
        require(len(obj) == len(pairs), "报告包含重复字段")
        return obj
    def reject(value):
        raise ValueError("不接受非有限数 " + value)
    try:
        report = json.loads(report_json(raw), object_pairs_hook=unique,
                            parse_float=Decimal, parse_constant=reject)
    except DecimalException as exc:
        raise ValueError("报告中的数字无法精确读取") from exc
    require(type(report) is dict, "终报须为一个 JSON 对象")
    return report


def read_reviewer(case, rid):
    require(rid != case["owner"], "不能自验")
    active = False
    starts = completed = 0
    calls, results, finals = set(), set(), []
    selectors = (b'"task_started"', b'"task_complete"', b'"turn_aborted"', b'"agent_message"',
                 b'"final_answer"', b'"function_call"', b'"custom_tool_call"',
                 b'"function_call_output"', b'"custom_tool_call_output"')
    for typ, p, stamp in records(rid, selectors):
        if typ == "meta":
            require(p.get("parent_thread_id") == case["owner"] and p.get("thread_source") == "subagent"
                    and not p.get("forked_from_id") and not p.get("subagent_history_start_ordinal")
                    and p.get("agent_path", "").split("/")[-1] == case["task"]
                    and utc(stamp) >= utc(case["created"]), "非本版专职新上下文验收线程")
            path = p["agent_path"]
            active = True
        elif typ == "task_started":
            starts += 1
        elif typ == "turn_aborted":
            raise ValueError("验收线程中断")
        elif typ == "task_complete":
            completed += 1
        elif typ in ("custom_tool_call", "function_call"):
            if p.get("name") not in {"send_message","wait_agent","list_agents","request_user_input_async",
                                      "send_message_to_user_async","spawn_agent","followup_task"}:
                calls.add(p.get("call_id"))
        elif typ in ("custom_tool_call_output", "function_call_output"):
            if p.get("call_id") in calls and p.get("output") and not finals:
                results.add(p["call_id"])
        elif typ == "message" and p.get("role") == "assistant" and p.get("phase") == "final_answer":
            finals.append(text_of(p).strip())
    require(active and starts == completed == len(finals) == 1 and results,
            "未找到专用验收轮次、实际工具回传或终报")
    return path, finals[0], len(results)


def check_parent(case, path, final):
    sent, delivered, received = set(), False, False
    selectors = (b'"spawn_agent"', b'"function_call_output"', b'"agent_message"')
    for typ, p, stamp in records(case["owner"], selectors):
        if typ == "meta":
            continue
        if utc(stamp) < utc(case["created"]):
            continue
        if typ == "function_call" and p.get("name") == "spawn_agent":
            a = json.loads(p["arguments"])
            if a.get("task_name") == case["task"] and a.get("fork_turns") == "none":
                sent.add(p["call_id"])
        if typ == "function_call_output" and p.get("call_id") in sent:
            delivered = json.loads(p["output"]).get("task_name") == path
        if typ == "agent_message" and p.get("author") == path:
            body = text_of(p)
            if body.startswith("Message Type: FINAL_ANSWER") and body.partition("Payload:")[2].strip() == final:
                received = True
    require(len(sent) == 1 and delivered and received, "未核对到新上下文派发、成功创建及同一终报回传")


def valid_text(x):
    return type(x) is str and bool(x.strip())


def assess(case, rid, report):
    require(report.get("version") == case["version"] and report.get("reviewer") == rid, "终报版本或验收人不匹配")
    status = report.get("status")
    require(status in (PASS, FAIL, UNKNOWN), "未知结论")
    for field in ("veto","open"):
        require(type(report.get(field)) is list and all(valid_text(v) for v in report[field]), "缺失或无效字段 " + field)
    if status == FAIL or report["veto"] or report["open"]:
        return FAIL, None
    if status != PASS:
        return UNKNOWN, None
    require(all(valid_text(report.get(k)) for k in ("test","counterexample","limits")), "缺实际验证、反例或局限")
    items = report.get("items")
    require(type(items) is list and len(items) == len(case["weights"]) == 5, "必须逐项列出五项分数和证据")
    scores = []
    for item, weight in zip(items, case["weights"]):
        require(type(item) is list and len(item) == 2 and valid_text(item[1]), "缺逐项证据")
        require(type(item[0]) in (int, Decimal, float), "分值必须是数字")
        score = Decimal(str(item[0]))
        require(score.is_finite() and 0 <= score <= weight, "分值无效或超出权重")
        scores.append(score if score else Decimal(0))
    # Even exact JSON decimals can round during addition under the default 28-digit
    # context. Reserve all needed places plus the integer part. If an extreme
    # exponent exhausts the resource bound, stop instead of rounding to a pass.
    try:
        with localcontext() as ctx:
            places = max(-n.as_tuple().exponent for n in scores)
            ctx.prec = min(10000, max(28, places + 4))
            ctx.traps[Inexact] = True
            total = sum(scores, Decimal(0))
    except DecimalException as exc:
        raise ValueError("分数精度超出可核验范围，禁止舍入放行") from exc
    return (PASS if total >= 95 else FAIL), str(total)


def check(args):
    case = load_case(args.directory)
    rid = thread_id(args.reviewer)
    path, raw, observations = read_reviewer(case, rid)
    check_parent(case, path, raw)
    report = parse_report(raw)
    state, score = assess(case, rid, report)
    require(case == load_case(args.directory), "核对期间版本变动")
    output(dict(status=state, score=score, agent=path, reviewer=rid, tool_results=observations,
                version=case["version"]), raw)
    return {PASS:0,FAIL:1,UNKNOWN:2}[state]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="action",required=True)
    f = sub.add_parser("freeze")
    f.add_argument("directory",type=Path)
    f.add_argument("--spec",required=True)
    f.add_argument("--weights",type=int,nargs=5,required=True)
    f.add_argument("--files",nargs="+",required=True)
    c = sub.add_parser("check")
    c.add_argument("directory",type=Path)
    c.add_argument("reviewer")
    args = parser.parse_args()
    try:
        return freeze(args) if args.action == "freeze" else check(args)
    except (ValueError, KeyError, TypeError, OSError, AttributeError, OverflowError) as exc:
        output(dict(status=UNKNOWN, reason=str(exc)))
        return 2


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main())
