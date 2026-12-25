"""只读核查剪辑单。时间一律为秒，素材路径相对 CSV。"""
import argparse
import csv
import json
import math
from pathlib import Path
import subprocess

HEAD = "段落,原件,源入,源出,成片入,成片出,画面任务,上屏组,声音".split(",")


def probe(path):
    if not path.is_file():
        raise ValueError("原件不可读 " + path.name)
    raw = subprocess.check_output([
        "ffprobe", "-v", "error", "-protocol_whitelist", "file",
        "-select_streams", "V:0", "-show_entries", "stream=duration",
        "-of", "json", str(path)])
    streams = json.loads(raw)["streams"]
    if not streams or streams[0].get("duration") in (None, "N/A"):
        raise ValueError("无视频轨或时长未知，请在剪辑软件核对 " + path.name)
    length = float(streams[0]["duration"])
    if not math.isfinite(length) or length <= 0:
        raise ValueError("视频轨时长异常")
    return length


def check(plan, fps):
    if not math.isfinite(fps) or fps <= 0:
        raise ValueError("请填实际成片帧率")
    cache, seen = {}, set()
    previous, end, frames = None, None, 0
    with plan.open(encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        if reader.fieldnames != HEAD:
            raise ValueError("表头应为 " + ",".join(HEAD))
        for row in reader:
            try:
                if None in row or any(not (row[k] or "").strip() for k in HEAD):
                    raise ValueError("字段缺漏，多余的英文逗号需放在引号内")
                group, path = row["段落"], plan.parent / row["原件"]
                a, b, u, v = (float(row[k]) for k in HEAD[2:6])
                if not all(math.isfinite(x) for x in (a,b,u,v)) or not (0 <= a < b and 0 <= u < v):
                    raise ValueError("入出点不合法")
                if path not in cache:
                    cache[path] = probe(path)
                if b > cache[path] + 0.001:
                    raise ValueError("源出点越界")
                start, stop = round(u * fps), round(v * fps)
                if stop <= start or abs((b-a)*fps - (stop-start)) > 1.001:
                    raise ValueError("时长不符，变速或转场请另用工程核对")
                if group == previous and start != end:
                    raise ValueError("同段主画面有空隙或重叠")
                if group != previous and (group in seen or (end is not None and start < end)):
                    raise ValueError("段落重复或时间倒退")
                seen.add(group)
                previous, end = group, stop
                frames += stop-start
            except (ValueError, OSError, subprocess.CalledProcessError) as exc:
                raise ValueError(f"第 {reader.line_num} 行 {exc}") from exc
    if not seen:
        raise ValueError("没有数据行")
    print(f"{len(seen)} 段，{len(cache)} 份原件，主画面合计 {frames} 帧。未检查内容、声音、字幕与剪辑质量。")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan", type=Path)
    parser.add_argument("--fps", type=float, required=True)
    args = parser.parse_args()
    try:
        check(args.plan, args.fps)
    except (OSError, ValueError, csv.Error) as exc:
        parser.error(str(exc))
