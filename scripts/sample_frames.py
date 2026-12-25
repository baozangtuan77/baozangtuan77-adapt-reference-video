"""从本地视频取三个位置的静帧，方便再回到原片核对。"""
import argparse
import math
from pathlib import Path
import shutil
import subprocess
import tempfile


def run():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("video", type=Path)
    parser.add_argument("start", type=float, help="起点，秒")
    parser.add_argument("end", type=float, help="终点，秒")
    parser.add_argument("--out", type=Path, default=Path("samples"))
    args = parser.parse_args()
    path = args.video.resolve()
    if not path.is_file():
        parser.error("请指定本地视频文件。")
    if not (0 <= args.start < args.end < math.inf):
        parser.error("起点应为非负数，终点要晚于起点。")
    if not all(shutil.which(tool) for tool in ("ffmpeg", "ffprobe")):
        parser.error("请安装带 ffprobe 的 FFmpeg，或改用播放器逐帧查看。")
    try:
        duration = float(subprocess.check_output([
            "ffprobe", "-v", "error", "-protocol_whitelist", "file",
            "-select_streams", "V:0", "-show_entries", "stream=duration",
            "-of", "csv=p=0", str(path)]))
        if not math.isfinite(duration) or args.end > duration:
            parser.error("指定区间超出视频轨时长。")
        args.out.mkdir(parents=True, exist_ok=True)
        directory = Path(tempfile.mkdtemp(prefix="frames-", dir=args.out))
        print(directory)
        for index, fraction in enumerate((0.1, 0.5, 0.9), 1):
            time = args.start + fraction * (args.end - args.start)
            dest = directory / f"{index}-{time:.4f}s.png"
            subprocess.run([
                "ffmpeg", "-nostdin", "-v", "error", "-n", "-protocol_whitelist",
                "file", "-ss", str(time), "-i", str(path), "-map", "0:V:0",
                "-frames:v", "1", str(dest)], check=True)
            if not dest.is_file() or not dest.stat().st_size:
                parser.error("未取到全部画面，请将区间前移或用播放器检查。")
    except (ValueError, OSError, subprocess.CalledProcessError) as exc:
        parser.error(f"无法读取视频轨或写出静帧，请检查格式和目录权限。{exc}")


if __name__ == "__main__":
    run()
