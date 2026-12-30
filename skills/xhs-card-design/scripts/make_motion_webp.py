#!/usr/bin/env python3
"""将帧序列、长图滚动或视频录屏合成为小红书图文兼容的 3:4 动画 WebP。

小红书网页端（creator.xiaohongshu.com）图文发布实测规则：
- 支持 png/jpg/jpeg/webp，拒绝 gif 和 live（实况图仅支持 App 端）。
- 动画 WebP（720×960、1080×1440 均已实测）在编辑页预览与 CDN 原图均保留动画。
- 列表封面缩略图会被转成首帧静态 JPG，因此第一帧必须本身是一张完整清晰的封面。
- 建议体积 ≤ 10MB（平台硬限 32MB），避免被压缩或加载慢。
"""

import argparse
import glob
import os
import shutil
import subprocess
import sys
from pathlib import Path
from PIL import Image


def parse_size(s: str) -> tuple[int, int]:
    w, h = s.lower().split("x")
    return int(w), int(h)


def fit_frame(im: Image.Image, target: tuple[int, int], mode: str, bg: tuple[int, int, int]) -> Image.Image:
    im = im.convert("RGB")
    tw, th = target
    if im.size == (tw, th):
        return im
    iw, ih = im.size
    if mode == "cover":
        scale = max(tw / iw, th / ih)
        nw, nh = round(iw * scale), round(ih * scale)
        resized = im.resize((nw, nh), Image.Resampling.LANCZOS)
        left = (nw - tw) // 2
        top = (nh - th) // 2
        return resized.crop((left, top, left + tw, top + th))
    else:  # contain
        scale = min(tw / iw, th / ih)
        nw, nh = round(iw * scale), round(ih * scale)
        resized = im.resize((nw, nh), Image.Resampling.LANCZOS)
        canvas = Image.new("RGB", (tw, th), bg)
        canvas.paste(resized, ((tw - nw) // 2, (th - nh) // 2))
        return canvas


def parse_hex_color(s: str) -> tuple[int, int, int]:
    s = s.lstrip("#")
    return int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16)


def save_animated_webp(frames: list[Image.Image], durations: list[int], out: Path, quality: int, max_mb: float) -> None:
    if len(frames) < 2:
        raise SystemExit("ERROR: 至少需要 2 帧才能生成动画 WebP")
    out.parent.mkdir(parents=True, exist_ok=True)
    q = quality
    while True:
        frames[0].save(
            out,
            format="WEBP",
            save_all=True,
            append_images=frames[1:],
            duration=durations,
            loop=0,
            quality=q,
            method=4,
        )
        size_mb = out.stat().st_size / (1024 * 1024)
        if size_mb <= max_mb or q <= 55:
            break
        q -= 10
    verify_webp(out, max_mb)


def verify_webp(out: Path, max_mb: float) -> None:
    size_mb = out.stat().st_size / (1024 * 1024)
    with Image.open(out) as im:
        is_anim = getattr(im, "is_animated", False)
        n_frames = getattr(im, "n_frames", 1)
        w, h = im.size
    status = "OK" if (is_anim and n_frames >= 2 and size_mb <= max_mb) else "WARN"
    print(f"{status} {out} size={w}x{h} frames={n_frames} animated={is_anim} file={size_mb:.2f}MB")
    if not is_anim or n_frames < 2:
        raise SystemExit("ERROR: 输出不是多帧动画 WebP")
    if size_mb > 32:
        raise SystemExit(f"ERROR: 文件 {size_mb:.2f}MB 超过小红书 32MB 硬限")


def cmd_frames(args: argparse.Namespace) -> None:
    paths = []
    for pat in args.inputs:
        matched = sorted(glob.glob(pat))
        paths.extend(matched if matched else [pat])
    if len(paths) < 2:
        raise SystemExit("ERROR: from-frames 至少需要 2 张输入图片")
    target = parse_size(args.size)
    bg = parse_hex_color(args.bg)
    frames = [fit_frame(Image.open(p), target, args.fit, bg) for p in paths]
    if "," in args.duration:
        durations = [int(x) for x in args.duration.split(",")]
        if len(durations) != len(frames):
            raise SystemExit("ERROR: 逗号分隔的 duration 数量必须和帧数一致")
    else:
        durations = [int(args.duration)] * len(frames)
    save_animated_webp(frames, durations, Path(args.out), args.quality, args.max_mb)


def cmd_scroll(args: argparse.Namespace) -> None:
    target = parse_size(args.size)
    tw, th = target
    im = Image.open(args.input).convert("RGB")
    scale = tw / im.width
    nh = round(im.height * scale)
    im = im.resize((tw, nh), Image.Resampling.LANCZOS)
    if nh <= th:
        raise SystemExit(f"ERROR: 缩放后高度 {nh}px 不大于目标高度 {th}px，无法滚动")
    max_y = nh - th
    steps = max(2, args.steps)
    frames = []
    durations = []
    # 首帧停留，保证列表静态封面与开场清晰
    frames.append(im.crop((0, 0, tw, th)))
    durations.append(args.hold_start)
    for i in range(1, steps):
        t = i / steps
        # 平滑缓动 ease-in-out
        eased = t * t * (3 - 2 * t)
        y = round(max_y * eased)
        frames.append(im.crop((0, y, tw, y + th)))
        durations.append(round(1000 / args.fps))
    # 尾帧停留
    frames.append(im.crop((0, max_y, tw, max_y + th)))
    durations.append(args.hold_end)
    save_animated_webp(frames, durations, Path(args.out), args.quality, args.max_mb)


def cmd_video(args: argparse.Namespace) -> None:
    if not shutil.which("ffmpeg"):
        raise SystemExit("ERROR: 未找到 ffmpeg")
    tw, th = parse_size(args.size)
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    if args.fit == "cover":
        vf = f"fps={args.fps},scale={tw}:{th}:force_original_aspect_ratio=increase,crop={tw}:{th}"
    else:
        bg = args.bg.lstrip("#")
        vf = f"fps={args.fps},scale={tw}:{th}:force_original_aspect_ratio=decrease,pad={tw}:{th}:(ow-iw)/2:(oh-ih)/2:color=0x{bg}"
    cmd = [
        "ffmpeg", "-y", "-i", args.input,
        "-vf", vf,
        "-vcodec", "libwebp",
        "-loop", "0",
        "-q:v", str(args.quality),
        "-preset", "picture",
        "-an",
        str(out),
    ]
    if args.duration:
        cmd[2:2] = ["-t", str(args.duration)]
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
    verify_webp(out, args.max_mb)


def main() -> None:
    p = argparse.ArgumentParser(description="生成小红书图文 3:4 动画 WebP")
    sub = p.add_subparsers(dest="cmd", required=True)

    p_f = sub.add_parser("from-frames", help="多张静态图/关键帧合成为动画 WebP")
    p_f.add_argument("inputs", nargs="+", help="按顺序输入的图片路径或通配符")
    p_f.add_argument("-o", "--out", required=True, help="输出 .webp 路径")
    p_f.add_argument("--size", default="1080x1440", help="输出尺寸，默认 1080x1440（可选 720x960）")
    p_f.add_argument("--duration", default="900", help="每帧毫秒数，单值或逗号分隔列表")
    p_f.add_argument("--fit", choices=["contain", "cover"], default="contain")
    p_f.add_argument("--bg", default="#FFFFFF", help="contain 模式底色")
    p_f.add_argument("--quality", type=int, default=82)
    p_f.add_argument("--max-mb", type=float, default=10.0)
    p_f.set_defaults(func=cmd_frames)

    p_s = sub.add_parser("from-scroll", help="将长截图生成平滑滚动的 3:4 动画 WebP")
    p_s.add_argument("input", help="输入长图路径")
    p_s.add_argument("-o", "--out", required=True, help="输出 .webp 路径")
    p_s.add_argument("--size", default="720x960", help="输出尺寸，默认 720x960（体积更小，可选 1080x1440）")
    p_s.add_argument("--fps", type=int, default=12, help="滚动帧率，默认 12")
    p_s.add_argument("--steps", type=int, default=24, help="滚动步数，默认 24")
    p_s.add_argument("--hold-start", type=int, default=1200, help="首帧停留毫秒数，默认 1200")
    p_s.add_argument("--hold-end", type=int, default=1200, help="尾帧停留毫秒数，默认 1200")
    p_s.add_argument("--quality", type=int, default=80)
    p_s.add_argument("--max-mb", type=float, default=10.0)
    p_s.set_defaults(func=cmd_scroll)

    p_v = sub.add_parser("from-video", help="将 mp4/mov/webm 录屏转为 3:4 动画 WebP")
    p_v.add_argument("input", help="输入视频路径")
    p_v.add_argument("-o", "--out", required=True, help="输出 .webp 路径")
    p_v.add_argument("--size", default="720x960", help="输出尺寸，默认 720x960")
    p_v.add_argument("--fps", type=int, default=12, help="帧率，默认 12")
    p_v.add_argument("--duration", type=float, default=None, help="截取时长（秒）")
    p_v.add_argument("--fit", choices=["contain", "cover"], default="contain")
    p_v.add_argument("--bg", default="#FFFFFF")
    p_v.add_argument("--quality", type=int, default=78)
    p_v.add_argument("--max-mb", type=float, default=10.0)
    p_v.set_defaults(func=cmd_video)

    args = p.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
