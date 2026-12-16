#!/usr/bin/env python3
"""hf_post.py — bộ công cụ hậu kỳ cho video xuất từ Higgsfield (chỉ cần ffmpeg).

Lệnh:
  contact   IN... -o sheet.jpg [-n 5]          Ảnh lưới N khung/clip để soát lỗi (mặt, tay, chữ).
  lastframe IN -o last.png                      Khung cuối của clip -> tải lên làm start_image cho clip sau (nối cảnh liền mạch).
  join      IN... -o out.mp4 [-t 0.6] [--trans fade]
                                                Ghép nhiều clip, chuyển cảnh mềm cả hình lẫn tiếng.
  grade     IN -o out.mp4 [--look film|warm|teal|none] [--grain 6] [--scale 1080]
                                                Hoàn thiện kiểu điện ảnh: màu, hạt phim, viền tối nhẹ,
                                                làm nét vừa phải, chuẩn âm lượng -14 LUFS (TikTok/Reels).
  subs      IN SRT -o out.mp4                   Gắn phụ đề tiếng Việt (font Noto/Inter).
  info      IN...                               Thông số: độ phân giải, fps, thời lượng, âm thanh.
"""
import argparse, json, os, subprocess, sys, tempfile

def run(cmd):
    print("+", " ".join(cmd[:6]), "..." if len(cmd) > 6 else "", file=sys.stderr)
    subprocess.run(cmd, check=True)

def probe(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-print_format", "json", "-show_format",
                          "-show_streams", path], capture_output=True, text=True, check=True).stdout
    d = json.loads(out)
    v = next(s for s in d["streams"] if s["codec_type"] == "video")
    a = next((s for s in d["streams"] if s["codec_type"] == "audio"), None)
    num, den = v["r_frame_rate"].split("/")
    return {"w": int(v["width"]), "h": int(v["height"]), "fps": float(num) / float(den),
            "dur": float(d["format"]["duration"]), "audio": a is not None}

def cmd_info(a):
    for f in a.inputs:
        p = probe(f)
        print(f"{f}: {p['w']}x{p['h']} {p['fps']:.2f}fps {p['dur']:.2f}s audio={'có' if p['audio'] else 'không'}")

def cmd_contact(a):
    tmp = tempfile.mkdtemp()
    rows = []
    for i, f in enumerate(a.inputs):
        dur = probe(f)["dur"]
        tiles = []
        for k in range(a.n):
            t = dur * (k + 0.5) / a.n
            out = os.path.join(tmp, f"{i}_{k}.jpg")
            run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t:.2f}", "-i", f, "-frames:v", "1",
                 "-vf", f"scale=270:-2,drawtext=text='{t:.1f}s':x=8:y=8:fontsize=20:fontcolor=white:box=1:boxcolor=black@0.5",
                 out])
            tiles.append(out)
        row = os.path.join(tmp, f"row{i}.jpg")
        ins = sum([["-i", t] for t in tiles], [])
        run(["ffmpeg", "-v", "error", "-y", *ins, "-filter_complex", f"hstack=inputs={len(tiles)}", row]
            if len(tiles) > 1 else ["cp", tiles[0], row])
        rows.append(row)
    ins = sum([["-i", r] for r in rows], [])
    run(["ffmpeg", "-v", "error", "-y", *ins, "-filter_complex", f"vstack=inputs={len(rows)}", a.o]
        if len(rows) > 1 else ["cp", rows[0], a.o])
    print(a.o)

def cmd_lastframe(a):
    run(["ffmpeg", "-v", "error", "-y", "-sseof", "-0.1", "-i", a.input, "-frames:v", "1", "-update", "1", a.o])
    print(a.o)

def cmd_join(a):
    infos = [probe(f) for f in a.inputs]
    w, h, fps = infos[0]["w"], infos[0]["h"], infos[0]["fps"]
    ins, fv, fa = [], [], []
    for i, f in enumerate(a.inputs):
        ins += ["-i", f]
        fv.append(f"[{i}:v]scale={w}:{h}:force_original_aspect_ratio=decrease,pad={w}:{h}:(ow-iw)/2:(oh-ih)/2,"
                  f"fps={fps},format=yuv420p,setpts=PTS-STARTPTS[v{i}]")
        src = f"[{i}:a]" if infos[i]["audio"] else f"anullsrc=r=48000:cl=stereo,atrim=0:{infos[i]['dur']}[s{i}];[s{i}]"
        fa.append(f"{src}aresample=48000,aformat=channel_layouts=stereo,asetpts=PTS-STARTPTS[a{i}]")
    chain, vprev, aprev, offset = [], "[v0]", "[a0]", 0.0
    for i in range(1, len(a.inputs)):
        offset += infos[i - 1]["dur"] - a.t
        chain.append(f"{vprev}[v{i}]xfade=transition={a.trans}:duration={a.t}:offset={offset:.3f}[vx{i}]")
        chain.append(f"{aprev}[a{i}]acrossfade=d={a.t}[ax{i}]")
        vprev, aprev = f"[vx{i}]", f"[ax{i}]"
    fc = ";".join(fv + fa + chain)
    run(["ffmpeg", "-v", "error", "-y", *ins, "-filter_complex", fc, "-map", vprev, "-map", aprev,
         "-c:v", "libx264", "-crf", "17", "-preset", "slow", "-pix_fmt", "yuv420p",
         "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", a.o])
    print(a.o)

LOOKS = {
    "film": "eq=contrast=1.06:saturation=0.92:gamma=0.98,curves=preset=medium_contrast",
    "warm": "eq=contrast=1.05:saturation=0.95,colorbalance=rs=0.04:gs=0.01:bs=-0.04:rh=0.03:bh=-0.03",
    "teal": "eq=contrast=1.07:saturation=0.9,colorbalance=rs=-0.05:bs=0.05:rh=0.05:bh=-0.05",
    "none": "null",
}

def cmd_grade(a):
    p = probe(a.input)
    vf = []
    if a.scale and a.scale > p["w"]:
        vf.append(f"scale={a.scale}:-2:flags=lanczos")
    vf += [LOOKS[a.look], "unsharp=5:5:0.45:5:5:0.0", "vignette=PI/6"]
    if a.grain > 0:
        vf.append(f"noise=alls={a.grain}:allf=t")
    vf.append("format=yuv420p")
    cmd = ["ffmpeg", "-v", "error", "-y", "-i", a.input, "-vf", ",".join(vf),
           "-c:v", "libx264", "-crf", "17", "-preset", "slow", "-movflags", "+faststart"]
    cmd += (["-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-c:a", "aac", "-b:a", "192k", "-ar", "48000"]
            if p["audio"] else ["-an"])
    run(cmd + [a.o])
    print(a.o)

def cmd_subs(a):
    style = "FontName=Inter,FontSize=13,Bold=1,PrimaryColour=&H00FFFFFF,OutlineColour=&H00000000,BorderStyle=1,Outline=1.6,Shadow=0,MarginV=60"
    srt = a.srt.replace("'", r"\'").replace(":", r"\:")
    run(["ffmpeg", "-v", "error", "-y", "-i", a.input, "-vf", f"subtitles='{srt}':force_style='{style}'",
         "-c:v", "libx264", "-crf", "17", "-preset", "slow", "-c:a", "copy", "-movflags", "+faststart", a.o])
    print(a.o)

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest="cmd", required=True)
    s = sp.add_parser("info"); s.add_argument("inputs", nargs="+"); s.set_defaults(fn=cmd_info)
    s = sp.add_parser("contact"); s.add_argument("inputs", nargs="+"); s.add_argument("-o", required=True)
    s.add_argument("-n", type=int, default=5); s.set_defaults(fn=cmd_contact)
    s = sp.add_parser("lastframe"); s.add_argument("input"); s.add_argument("-o", required=True); s.set_defaults(fn=cmd_lastframe)
    s = sp.add_parser("join"); s.add_argument("inputs", nargs="+"); s.add_argument("-o", required=True)
    s.add_argument("-t", type=float, default=0.6); s.add_argument("--trans", default="fade"); s.set_defaults(fn=cmd_join)
    s = sp.add_parser("grade"); s.add_argument("input"); s.add_argument("-o", required=True)
    s.add_argument("--look", choices=LOOKS, default="film"); s.add_argument("--grain", type=int, default=6)
    s.add_argument("--scale", type=int, default=0); s.set_defaults(fn=cmd_grade)
    s = sp.add_parser("subs"); s.add_argument("input"); s.add_argument("srt"); s.add_argument("-o", required=True); s.set_defaults(fn=cmd_subs)
    a = ap.parse_args(); a.fn(a)

if __name__ == "__main__":
    main()
