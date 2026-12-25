"""将连续等速剪辑单转为本地 MP4。--demo 用测试图和轻微噪声验证安装。"""
import argparse
import csv
import json
from functools import lru_cache
import math
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

sys.dont_write_bytecode = True
from check_cuts import HEAD, check


def ff(*args, cwd=None):
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-xerror", "-n",
                    *map(str, args)], cwd=cwd, check=True)


def streams(path):
    return json.loads(subprocess.check_output([
        "ffprobe", "-v", "error", "-protocol_whitelist", "file",
        "-show_streams", "-of", "json", str(path)]))["streams"]


def make_demo(folder):
    rows = [HEAD]
    for i, pattern in enumerate(["testsrc2", "smptebars"]):
        name = f"测试画面{i+1}.mp4"
        ff("-f", "lavfi", "-i", pattern + "=s=360x640:r=30:d=3",
           "-f", "lavfi", "-i", "anoisesrc=amplitude=0.015:duration=3:sample_rate=48000",
           "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", folder / name)
        rows.append(["试剪", name, 0.5, 2.5, i*2, i*2+2, "切换测试画面",
                     "同一标题跨两个镜头", "原声" if i == 0 else "静音"])
    plan = folder / "剪辑单.csv"
    with plan.open("w", encoding="utf-8-sig", newline="") as f:
        csv.writer(f).writerows(rows)
    return plan


def stamp(frame, fps):
    sec, ms = divmod(round(frame * 1000 / fps), 1000)
    return f"{sec//3600:02}:{sec//60%60:02}:{sec%60:02},{ms:03}"


def prepare(plan, fps, mix):
    check(plan, fps)
    clips, labels = [], []
    cursor = 0
    with plan.open(encoding="utf-8-sig", newline="") as f:
        for i, row in enumerate(csv.DictReader(f), 2):
            start, end = [round(float(row[k])*fps) for k in HEAD[4:6]]
            if start != cursor:
                raise ValueError(f"第 {i} 行画面不连续，请从 0 秒排到结尾，不留空档")
            mode = row["声音"].strip()
            if mode not in (["混音"] if mix else ["原声", "静音"]):
                raise ValueError(f"第 {i} 行声音需写原声或静音。如传 --mix，每行均需写混音")
            label = row["上屏组"].strip()
            if label not in ("无", "-"):
                if labels and labels[-1][1:] == [start, label]:
                    labels[-1][1] = end
                else:
                    labels.append([start, end, label])
            src = (plan.parent / row["原件"]).resolve()
            samples = round(end * 48000 / fps) - round(start * 48000 / fps)
            clips.append((src, float(row["源入"]), float(row["源出"]),
                          end-start, samples, mode))
            cursor = end
    if mix:
        tracks = [t for t in streams(mix) if t["codec_type"] == "audio"]
        duration = float(tracks[0].get("duration", 0)) if tracks else 0
        if duration <= 0 or not math.isfinite(duration) or abs(duration - cursor/fps) > 1/fps:
            raise ValueError("整条混音轨须从零开始且与成片等长，建议用 WAV")
    return clips, labels, cursor


@lru_cache(maxsize=1)
def scale_options():
    return subprocess.check_output(["ffmpeg", "-hide_banner", "-h", "filter=scale"],
                                   stderr=subprocess.STDOUT)


def segment(dst, clip, fps, size):
    src, begin, stop, count, samples, mode = clip
    w, h = size
    args = ["-ss", f"{begin:.9f}", "-t", f"{stop-begin:.9f}",
            "-protocol_whitelist", "file", "-i", src]
    tracks = streams(src)
    video = next(t for t in tracks if t["codec_type"] == "video"
                 and not t.get("disposition", {}).get("attached_pic"))
    hdr = video.get("color_transfer") in ("smpte2084", "arib-std-b67")
    color = "out_color_matrix=bt709:out_range=tv"
    if b"out_transfer" in scale_options():
        color += ":out_transfer=bt709:out_primaries=bt709:reset_sar=1"
    elif hdr or video.get("color_primaries") == "bt2020":
        raise ValueError("当前 FFmpeg 不能统一 HDR 色彩，请升级或先导出 SDR 副本")
    if hdr:
        print("检测到 HDR，将生成 SDR 预览，请对照原件复核肤色和高光。")
    if mode == "原声":
        if not any(t["codec_type"] == "audio" for t in tracks):
            raise ValueError(f"{src.name} 无音轨，核实后选静音或准备整条混音")
        track = "0:a:0"
    else:
        args += ["-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo"]
        track = "1:a:0"
    vf = (f"fps={fps},scale={w}:{h}:force_original_aspect_ratio=decrease:"
          f"force_divisible_by=2:{color},pad={w}:{h}:(ow-iw)/2:(oh-ih)/2,setsar=1,"
          f"tpad=stop_mode=clone:stop=2,trim=end_frame={count},setpts=PTS-STARTPTS")
    af = (f"aresample=48000:async=1:first_pts=0,apad=whole_len={samples},"
          f"atrim=end_sample={samples},asetpts=PTS-STARTPTS")
    ff(*args, "-map", "0:V:0", "-map", track, "-vf", vf, "-af", af,
       "-map_metadata", "-1", "-map_chapters", "-1", "-c:v", "libx264",
       "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
       "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p",
       "-ac", "2", "-c:a", "pcm_s16le", dst)


def export(plan, folder, fps, size, mix):
    clips, labels, frames = prepare(plan, fps, mix)
    with tempfile.TemporaryDirectory(dir=folder) as tmp:
        work = Path(tmp)
        with (work / "cuts.txt").open("w", encoding="ascii") as f:
            for i, clip in enumerate(clips):
                segment(work / f"{i}.mov", clip, fps, size)
                f.write(f"file {i}.mov\nduration {clip[3]/fps:.9f}\n")
        extra = ["-protocol_whitelist", "file", "-i", mix] if mix else []
        ff("-f", "concat", "-safe", "1", "-i", "cuts.txt", *extra,
           "-map", "0:v:0", "-map", "1:a:0" if mix else "0:a:0",
           "-map_metadata", "-1", "-map_chapters", "-1", "-c:v", "copy",
           "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
           "-movflags", "+faststart", "preview.mp4", cwd=work)
        result = work / "preview.mp4"
        video, audio = streams(result)
        if (video["codec_name"] != "h264" or audio["codec_name"] != "aac"
                or int(video["nb_frames"]) != frames
                or (video["width"], video["height"]) != size
                or any(abs(float(t["duration"])-frames/fps) > max(1/fps, 0.04)
                       for t in (video, audio))):
            raise ValueError("导出帧数、编码、尺寸或音画时长异常，请复核源文件和时间轴")
        ff("-i", result, "-f", "null", "-")
        if labels:
            with (folder / "预览.srt").open("x", encoding="utf-8") as f:
                for i, (start, end, label) in enumerate(labels, 1):
                    f.write(f"{i}\n{stamp(start,fps)} --> {stamp(end,fps)}\n")
                    f.write(label.replace("｜", "\n") + "\n\n")
        result.rename(folder / "预览.mp4")
    print(f"已导出 {frames} 帧，{frames/fps:.3f} 秒。请播放核对切点、声音和外挂字幕。")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan", nargs="?", type=Path, help="UTF-8 剪辑单 CSV")
    parser.add_argument("--demo", action="store_true", help="生成并试剪 4 秒合成素材")
    parser.add_argument("--out", type=Path, required=True, help="输出父目录，每次另建子目录")
    parser.add_argument("--fps", type=float, default=30)
    parser.add_argument("--size", default="1080x1920", help="宽x高，均为偶数")
    parser.add_argument("--mix", type=Path, help="从第 0 秒开始的整条成品混音文件")
    args = parser.parse_args()
    if (args.plan is None) != args.demo or (args.demo and args.mix):
        parser.error("请选择剪辑单或 --demo，演示无需混音文件")
    for tool in ("ffmpeg", "ffprobe"):
        if not shutil.which(tool):
            parser.error(f"找不到 {tool}，请按安装指南配置并重开终端和助手")
    try:
        size = (360, 640) if args.demo else tuple(map(int, args.size.split("x")))
        fps = 30 if args.demo else args.fps
        if (len(size) != 2 or any(n <= 0 or n % 2 for n in size)
                or not math.isfinite(fps) or not 1 <= fps <= 120):
            parser.error("请用 1080x1920 这样的偶数尺寸及 1–120 fps")
        args.out.mkdir(parents=True, exist_ok=True)
        folder = Path(tempfile.mkdtemp(prefix="cut-", dir=args.out.resolve()))
        print("本次输出", folder, flush=True)
        plan = make_demo(folder) if args.demo else args.plan.resolve()
        export(plan, folder, fps, size, args.mix.resolve() if args.mix else None)
    except (ValueError, csv.Error, OSError, KeyError, subprocess.CalledProcessError) as exc:
        parser.error(f"制作中止。请检查原件、路径、编码和剪辑单。{exc}")


if __name__ == "__main__":
    main()
