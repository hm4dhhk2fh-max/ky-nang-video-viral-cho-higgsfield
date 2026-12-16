# Bộ công cụ & skill điện ảnh AI đã chọn lọc (cập nhật 12/2026)

Danh sách đã được **đọc và kiểm tra** (không có lệnh mạng, không có chỉ thị ẩn, giấy phép cho phép dùng).
Cài nhanh toàn bộ skill: `bash scripts/cai-dat-skill.sh` (tải bản gốc từ GitHub về `~/.claude/skills/`, repo này không chép lại mã của người khác).

## 1. Skill "đạo diễn" cho Claude: viết prompt, phân cảnh, giữ chân người xem

| Skill | Giấy phép | Dùng để | Ghi chú |
|---|---|---|---|
| **higgsfield-viral-realism** (repo này) | — | Quy trình Higgsfield từ đầu đến cuối: ảnh nhân vật, video, hậu kỳ | Đọc đầu tiên |
| [smixs/visual-skills](https://github.com/smixs/visual-skills) `video` + `image` | CC BY 4.0, phải ghi tên Serge Shima | Đạo diễn AI: kịch tính, 3 chi tiết, phân tích chỗ khán giả bỏ đi, từ vựng máy quay và ánh sáng, file riêng cho **Seedance 2.5** | Tốt nhất cho chất lượng câu chuyện |
| [OSideMedia/higgsfield-ai-prompt-skill](https://github.com/OSideMedia/higgsfield-ai-prompt-skill) | MIT | 35 skill con cho Higgsfield: Cinema Studio 2.5 đến 4.0, camera, Soul ID, shotlist, VFX, âm thanh, chẩn đoán lỗi | Đã ngừng cập nhật (v3.42.0, dữ liệu model đến 26/09/2026), kiểm tra lại với `models_explore` |
| [LearnPrompt/awesome-seedance](https://github.com/LearnPrompt/awesome-seedance) | MIT | Skill theo thể loại: production-workflow, **epic-fantasy-scifi** (hợp phim cổ trang đánh trận), storyboard-grid, prompt-library | Đã cài 5 skill hữu ích nhất |
| [dexhunter/seedance2-skill](https://github.com/dexhunter/seedance2-skill) | MIT | Hệ tham chiếu @Image/@Video, đoạn có mốc thời gian, mẫu prompt | Viết cho Seedance 2.0 (giới hạn 15 giây), với 2.5 thì giới hạn là 30 giây |
| [sirioberati/ai-filmmaking-camera-control-seedance-2-5](https://github.com/sirioberati/ai-filmmaking-camera-control-seedance-2-5) | MIT | Ngôn ngữ chuyển động máy quay cho Seedance 2.5 | Tham khảo |

## 2. Dựng, chỉnh sửa, hậu kỳ (chạy được trên máy không GPU)

| Công cụ | Giấy phép | Dùng để |
|---|---|---|
| `higgsfield-viral-realism/scripts/hf_post.py` (repo này) | — | Ghép crossfade, chỉnh màu film/warm/teal, grain, chuẩn âm -14 LUFS, phụ đề, contact sheet |
| [kajisho5/ffmpeg-skill](https://github.com/kajisho5/ffmpeg-skill) | MIT | 41 công cụ ffmpeg dạng MCP: cắt, ghép, tốc độ, ổn định hình, LUT… |
| [WyattBlue/auto-editor](https://github.com/WyattBlue/auto-editor) | Unlicense | Tự cắt khoảng lặng, dựng nhanh vlog/UGC |
| [remotion-dev/remotion](https://github.com/remotion-dev/remotion) | Giấy phép riêng (miễn phí cho cá nhân/công ty nhỏ) | Dựng video bằng code React: chữ động, intro, template |
| [heygen-com/hyperframes](https://github.com/heygen-com/hyperframes) | xem repo | Dựng motion graphics bằng HTML cho agent |
| [jordanrendric/claude-video-vision](https://github.com/jordanrendric/claude-video-vision) | MIT | Cho Claude "xem" video (trích khung + phiên âm) để tự QC |
| [buxuku/SmartSub](https://github.com/buxuku/SmartSub) | xem repo | Tạo và dịch phụ đề tự động (Whisper) |
| [OpenMontageInc/OpenMontage](https://github.com/OpenMontageInc/OpenMontage) | AGPL, chú ý khi dùng thương mại | Pipeline dựng montage tự động |

## 3. Nâng chất lượng 480p → 4K KHÔNG cần Higgsfield

### Chạy ngay trong repo này (CPU hoặc GPU)
`higgsfield-viral-realism/scripts/upscale_4k.py`: AI Real-ESRGAN (realesr-general-x4v3) phóng x4 rồi lanczos về 2160x3840, giữ âm thanh.
```bash
pip install torch numpy        # ~5GB; có GPU NVIDIA thì nhanh gấp hàng chục lần
# tải 2 model (4.9MB mỗi cái) từ github.com/xinntao/Real-ESRGAN/releases/tag/v0.2.5.0
python3 upscale_4k.py phim.mp4 -o phim_4k.mp4 --model realesr-general-x4v3.pth \
        --wdn realesr-general-wdn-x4v3.pth --denoise 0.4 --mix 0.6
python3 hf_post.py grade phim_4k.mp4 --look teal --grain 3 -o phim_4k_final.mp4
```
- Tốc độ đo thực tế: CPU 4 nhân ≈ 0,26 khung/giây (phim 2 phút ≈ 3 tiếng); GPU tầm trung: vài phút.
- Mẹo: nâng từ bản **chưa thêm hạt phim**, chỉnh màu/hạt **sau**; `--denoise 0.4 --mix 0.6` tránh da "mịn sáp".
- Giới hạn: Real-ESRGAN làm nét và sạch vệt nén, nhưng **không tự vẽ thêm chi tiết thật** (lỗ chân lông, sợi tóc). Muốn vậy cần model sinh (diffusion) bên dưới.

### Đỉnh cao nhất hiện nay (cần GPU NVIDIA, tốt nhất ≥ 16–24GB VRAM)
| Công cụ | Giấy phép | Điểm mạnh |
|---|---|---|
| [ByteDance-Seed/SeedVR](https://github.com/ByteDance-Seed/SeedVR) (**SeedVR2**, ICLR 2026) | Apache-2.0 | Khôi phục video 1 bước bằng diffusion, tự tạo chi tiết thật, lên 4K. Model card lưu ý có thể **quá nét** với video AI vốn đã sạch, nên chỉnh mức. |
| [numz/ComfyUI-SeedVR2_VideoUpscaler](https://github.com/numz/ComfyUI-SeedVR2_VideoUpscaler) | Apache-2.0 | Bản ComfyUI chính thức của SeedVR2, có chia khối cho GPU ít VRAM |
| [OpenImagingLab/FlashVSR](https://github.com/OpenImagingLab/FlashVSR) + [FlashVSR_Plus](https://github.com/OpenImagingLab/FlashVSR_Plus) (CVPR 2026) | Apache-2.0 | Diffusion gần thời gian thực, nhanh hơn SeedVR2, giữ ổn định giữa các khung |
| [sczhou/Upscale-A-Video](https://github.com/sczhou/Upscale-A-Video) (CVPR 2024) | xem repo (phi thương mại) | Diffusion, ổn định thời gian tốt |
| [k4yt3x/video2x](https://github.com/k4yt3x/video2x) | AGPL | Khung dễ dùng: Real-ESRGAN / Real-CUGAN + nội suy RIFE |
| [TNTwise/REAL-Video-Enhancer](https://github.com/TNTwise/REAL-Video-Enhancer) | GPL | Giao diện đồ họa: upscale + 24→60fps |
| [AaronFeng753/Waifu2x-Extension-GUI](https://github.com/AaronFeng753/Waifu2x-Extension-GUI) | xem repo | Windows GUI, nhiều engine, chạy cả card AMD/Intel |
| [hzwer/ECCV2022-RIFE](https://github.com/hzwer/ECCV2022-RIFE) / [FILM](https://github.com/google-research/frame-interpolation) | MIT / Apache-2.0 | Nội suy khung hình: 24fps → 48/60fps mượt |

### Không có GPU riêng
- **Thuê GPU theo giờ** (RunPod, Vast.ai, Google Colab): chạy SeedVR2/FlashVSR qua ComfyUI, phim 2 phút ~vài chục phút.
- **Phần mềm trả phí**: Topaz Video AI (chuẩn mực ngành, ~$299/năm, có model Starlight dạng diffusion), UniFab, VideoProc.
- **Web**: TensorPix, CapCut (bản trả phí có nâng 4K).
- **Lưu ý**: từ 480p lên 4K là phóng 4,5 lần, mọi công cụ đều phải "đoán" chi tiết. Cách cho chất lượng thật nhất vẫn là tạo gốc ở 1080p rồi mới nâng 4K.

## 4. Phần mềm chuyên nghiệp hàng đầu thế giới (không mã nguồn mở, để tham khảo)

- **DaVinci Resolve** (bản miễn phí rất mạnh): chỉnh màu tiêu chuẩn Hollywood, Fairlight âm thanh, Magic Mask.
- **Topaz Video AI**: upscale và khử nhiễu tốt nhất hiện nay (trả phí, cần GPU).
- **Adobe Premiere / After Effects**: dựng và VFX; **CapCut**: dựng nhanh cho TikTok, có template theo trend.
- **ElevenLabs / Suno**: giọng đọc và nhạc. Trong Higgsfield đã có `generate_audio`, `/sfx`, `/dubbing`, `sync_so` (khớp môi).

## 5. Quy trình "đỉnh cao" đề xuất

1. **Kịch bản**: smixs `video` (kịch tính, giữ chân người xem) + `seedance-epic-fantasy-scifi` cho cảnh hoành tráng.
2. **Nhân vật**: ảnh nhân vật / character sheet (`/character-sheet`, Soul ID) để giữ khuôn mặt.
3. **Bản nháp 480p** bằng Seedance 2.5 → contact sheet (`hf_post.py contact`) → sửa prompt.
4. **Bản chính 1080p** (`draft_job_id`) → `upscale_video` nếu cần 4K.
5. **Âm thanh**: `/sfx`, nhạc, lồng tiếng → `sync_so` nếu có thoại.
6. **Hậu kỳ**: `hf_post.py join` → `grade` → `subs`; hoặc DaVinci Resolve để chỉnh màu sâu.
7. **Kiểm tra viral**: `virality_predictor` trước khi đăng; gắn nhãn nội dung AI.
