#!/usr/bin/env python3
"""Nâng video lên 4K bằng AI (Real-ESRGAN realesr-general-x4v3), không cần Higgsfield.

Chạy được cả trên CPU (chậm) lẫn GPU NVIDIA (nhanh). Cần: ffmpeg, torch, numpy.
Model: https://github.com/xinntao/Real-ESRGAN/releases/download/v0.2.5.0/realesr-general-x4v3.pth
Kiến trúc SRVGGNetCompact viết lại theo Real-ESRGAN (BSD-3-Clause, Xintao Wang và cộng sự).

Ví dụ:
  python3 upscale_4k.py vao.mp4 -o ra_4k.mp4 --model realesr-general-x4v3.pth
  python3 upscale_4k.py vao.mp4 -o thu.mp4 --model ... --seconds 3   # chạy thử 3 giây
  # Giữ kết cấu da (khuyên dùng cho người thật), cần thêm model wdn cùng trang release:
  python3 upscale_4k.py vao.mp4 -o ra_4k.mp4 --model realesr-general-x4v3.pth \
      --wdn realesr-general-wdn-x4v3.pth --denoise 0.4
Thêm --mix 0.6 để trộn với ảnh gốc phóng to, đỡ "mịn sáp".
Mẹo: nâng 4K từ bản CHƯA thêm hạt phim, rồi mới chỉnh màu/thêm hạt (hf_post.py grade) ở 4K.
Mặc định: AI x4, rồi lanczos về 2160x3840 (video dọc) hoặc 3840x2160 (video ngang).
Âm thanh được giữ nguyên.
"""
import argparse, json, subprocess, sys, time

import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F


class SRVGGNetCompact(nn.Module):
    def __init__(self, num_feat=64, num_conv=32, upscale=4):
        super().__init__()
        self.upscale = upscale
        body = [nn.Conv2d(3, num_feat, 3, 1, 1), nn.PReLU(num_parameters=num_feat)]
        for _ in range(num_conv):
            body += [nn.Conv2d(num_feat, num_feat, 3, 1, 1), nn.PReLU(num_parameters=num_feat)]
        body.append(nn.Conv2d(num_feat, 3 * upscale * upscale, 3, 1, 1))
        self.body = nn.ModuleList(body)
        self.upsampler = nn.PixelShuffle(upscale)

    def forward(self, x):
        out = x
        for m in self.body:
            out = m(out)
        out = self.upsampler(out)
        return out + F.interpolate(x, scale_factor=self.upscale, mode="nearest")


def probe(path):
    j = json.loads(subprocess.check_output([
        "ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
        "stream=width,height,r_frame_rate,nb_frames", "-of", "json", path]))["streams"][0]
    num, den = map(int, j["r_frame_rate"].split("/"))
    return j["width"], j["height"], num / den, int(j.get("nb_frames", 0) or 0)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("input")
    ap.add_argument("-o", required=True)
    ap.add_argument("--model", required=True, help="đường dẫn realesr-general-x4v3.pth")
    ap.add_argument("--wdn", help="đường dẫn realesr-general-wdn-x4v3.pth (để chỉnh --denoise)")
    ap.add_argument("--denoise", type=float, default=1.0,
                    help="0..1: 1 = khử nhiễu mạnh (da mịn), 0.3-0.5 = giữ kết cấu da tự nhiên")
    ap.add_argument("--mix", type=float, default=1.0,
                    help="tỉ lệ AI so với phóng to bicubic (1 = 100%% AI; 0.6 = giữ kết cấu gốc hơn)")
    ap.add_argument("--target", default="auto", help="auto (4K theo chiều video) | WxH | none (giữ x4)")
    ap.add_argument("--start", type=float, default=0, help="bắt đầu từ giây thứ N (chạy theo đoạn)")
    ap.add_argument("--no-audio", action="store_true", help="không ghép âm thanh (khi chạy theo đoạn)")
    ap.add_argument("--seconds", type=float, default=0, help="chỉ xử lý N giây đầu (chạy thử)")
    ap.add_argument("--crf", type=int, default=16)
    ap.add_argument("--preset", default="slow", help="preset x264 (veryfast cho bản trung gian)")
    ap.add_argument("--threads", type=int, default=0)
    a = ap.parse_args()

    dev = "cuda" if torch.cuda.is_available() else "cpu"
    if a.threads:
        torch.set_num_threads(a.threads)
    net = SRVGGNetCompact()
    sd = torch.load(a.model, map_location="cpu", weights_only=True)
    sd = sd.get("params", sd)
    if a.wdn and a.denoise < 1:
        # Real-ESRGAN "denoise strength": pha trọng số model khử nhiễu mạnh và model wdn (giữ chi tiết)
        sw = torch.load(a.wdn, map_location="cpu", weights_only=True)
        sw = sw.get("params", sw)
        sd = {k: a.denoise * sd[k] + (1 - a.denoise) * sw[k] for k in sd}
    net.load_state_dict(sd)
    net.eval().to(dev)
    half = dev == "cuda"
    if half:
        net.half()

    w, h, fps, n = probe(a.input)
    ow, oh = w * 4, h * 4
    if a.target == "auto":
        tw, th = (2160, 3840) if h > w else (3840, 2160)
    elif a.target == "none":
        tw, th = ow, oh
    else:
        tw, th = map(int, a.target.lower().split("x"))
    if a.seconds:
        n = int(a.seconds * fps)

    dec = ["ffmpeg", "-v", "error"] + (["-ss", str(a.start)] if a.start else []) + ["-i", a.input]
    if a.seconds:
        dec += ["-t", str(a.seconds)]
    dec += ["-f", "rawvideo", "-pix_fmt", "rgb24", "-"]
    vf = f"scale={tw}:{th}:flags=lanczos,format=yuv420p" if (tw, th) != (ow, oh) else "format=yuv420p"
    enc = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{ow}x{oh}",
           "-r", f"{fps}", "-i", "-"] + ([] if a.no_audio else ["-i", a.input, "-map", "0:v", "-map", "1:a?"]) + ["-vf", vf,
           "-c:v", "libx264", "-preset", a.preset, "-crf", str(a.crf), "-c:a", "copy", "-shortest"]
    if a.seconds:
        enc += ["-t", str(a.seconds)]
    enc += ["-movflags", "+faststart", a.o]
    pd = subprocess.Popen(dec, stdout=subprocess.PIPE)
    pe = subprocess.Popen(enc, stdin=subprocess.PIPE)
    fsz = w * h * 3
    t0, i = time.time(), 0
    with torch.inference_mode():
        while True:
            buf = pd.stdout.read(fsz)
            if len(buf) < fsz:
                break
            x = torch.from_numpy(np.frombuffer(buf, np.uint8).reshape(h, w, 3).copy())
            x = x.permute(2, 0, 1).unsqueeze(0).to(dev).float().div_(255)
            if half:
                x = x.half()
            y = net(x)
            if a.mix < 1:
                y = a.mix * y + (1 - a.mix) * F.interpolate(x, scale_factor=4, mode="bicubic", align_corners=False)
            y = y.clamp_(0, 1).mul_(255).round_().byte()[0].permute(1, 2, 0).cpu().numpy()
            pe.stdin.write(y.tobytes())
            i += 1
            if i % 24 == 0 or i == n:
                el = time.time() - t0
                eta = (n - i) * el / i if n else 0
                print(f"\r{i}/{n or '?'} khung | {i/el:.2f} khung/giây | còn ~{eta/60:.0f} phút", end="", file=sys.stderr, flush=True)
    pe.stdin.close()
    pe.wait()
    pd.wait()
    print(f"\nXong: {a.o} ({tw}x{th}) sau {(time.time()-t0)/60:.1f} phút", file=sys.stderr)


if __name__ == "__main__":
    main()
