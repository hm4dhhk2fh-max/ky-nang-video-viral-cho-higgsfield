# ky-nang-video-viral-cho-higgsfield

Kỹ năng (Claude skill) và công cụ hỗ trợ làm video AI **chân thật, dễ viral** trên [Higgsfield](https://higgsfield.ai) — TikTok, Reels, Shorts.

## Nội dung

| Thư mục | Mô tả |
|---|---|
| `higgsfield-viral-realism/` | Claude skill: quy trình, công thức prompt "chống mùi AI", chọn model, hook 3 giây, phim nhiều đoạn, bảng công cụ Higgsfield, an toàn & đạo đức |
| `higgsfield-viral-realism/references/` | Bộ từ khoá realism, các format video viral + checklist trước khi đăng |
| `higgsfield-viral-realism/scripts/upscale_4k.py` | Nâng video lên 4K bằng AI Real-ESRGAN, không cần Higgsfield (CPU/GPU) |
| `higgsfield-viral-realism/scripts/hf_post.py` | Công cụ hậu kỳ (chỉ cần ffmpeg): soát khung hình, lấy khung cuối nối cảnh, ghép có chuyển cảnh, chỉnh màu điện ảnh + hạt phim + chuẩn âm lượng -14 LUFS, gắn phụ đề |
| `phim/` | Kịch bản + prompt mẫu: "Thái Tử Đeo Kính" (30s) và "Thái Tử Xuất Chinh" (2 phút, 4 đoạn × 30s) |
| `CONG-CU.md` | **Bộ skill & công cụ điện ảnh AI hàng đầu đã chọn lọc**: đạo diễn AI, Seedance 2.5, dựng/hậu kỳ, upscale, phần mềm chuyên nghiệp, quy trình đề xuất |
| `NANG-4K-TREN-MAY.md` | Hướng dẫn nâng 4K trên máy có card NVIDIA (Real-ESRGAN, SeedVR2) |
| `scripts/cai-dat-skill.sh` | Cài một lệnh tất cả skill đã chọn vào `~/.claude/skills` (tải bản gốc, giữ giấy phép) |

## Cài skill

- **Claude.ai:** nén thư mục `higgsfield-viral-realism/` thành `.zip` rồi tải lên ở Settings → Capabilities → Skills.
- **Claude Code:** chép thư mục `higgsfield-viral-realism/` vào `~/.claude/skills/`.

Cần kết nối Higgsfield MCP để Claude gọi được các công cụ sinh ảnh/video.

## Hậu kỳ nhanh

```bash
S=higgsfield-viral-realism/scripts/hf_post.py
python3 $S contact phan*.mp4 -o soat.jpg -n 5
python3 $S join phan1.mp4 phan2.mp4 phan3.mp4 phan4.mp4 -o noi.mp4 -t 0.8
python3 $S grade noi.mp4 -o final.mp4 --look warm --grain 5
```

## Lưu ý

- Ảnh/video kết quả **không** được đưa lên repo (xem `.gitignore`) vì có khuôn mặt người thật.
- Không dùng để giả mạo người thật, làm tin giả; luôn gắn nhãn "Nội dung do AI tạo" khi đăng.
