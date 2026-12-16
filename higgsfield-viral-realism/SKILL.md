---
name: higgsfield-viral-realism
description: Lên kịch bản, viết prompt và tạo video ngắn chân thật, dễ viral trên Higgsfield (TikTok, Reels, Shorts). Dùng khi người dùng muốn làm video AI "như thật", video UGC, video kiểu quay điện thoại, video có hook mạnh, hoặc hỏi cách làm video Higgsfield dễ viral. Bao gồm chọn model, công thức prompt chống "mùi AI", cấu trúc hook 3 giây, kiểm tra virality_predictor trước khi đăng.
---

# Higgsfield Viral Realism

Mục tiêu: video trông như người thật quay bằng điện thoại, có hook trong 1–3 giây đầu, giữ người xem tới cuối, và được kiểm tra trước khi đăng.

## Quy trình (làm theo thứ tự)

1. **Hỏi nhanh 4 điều** (nếu người dùng chưa nói): nền tảng (TikTok/Reels/Shorts), chủ đề/sản phẩm, cảm xúc muốn gây ra (bất ngờ, buồn cười, tò mò, "thoả mãn", đồng cảm), ngân sách credit.
2. **Chọn format viral** từ `references/formats.md` (POV, "không ai nói với bạn…", trước/sau, phỏng vấn đường phố, unboxing, plot twist…).
3. **Viết kịch bản theo nhịp**: Hook (0–2s) → Tăng căng thẳng (2–8s) → Payoff/twist (cuối) → vòng lặp (khung cuối nối được về khung đầu để xem lại).
4. **Viết prompt** theo công thức ở dưới + bộ "chống mùi AI" trong `references/realism-prompts.md`.
5. **Chọn model** (bảng dưới). Mặc định `auto` (Seedance 2.5).
6. **Báo giá trước**: gọi `estimate_video_cost`, cho người dùng xem số credit, chờ đồng ý. Không bao giờ tự sinh khi chưa được duyệt.
7. **Làm nháp rẻ trước**: Seedance 2.5 với `resolution: "480p"` (draft) → duyệt → nâng lên 1080p bằng `draft_job_id`. Tiết kiệm credit khi thử nhiều hook.
8. **Sinh** bằng `generate_video` (`aspect_ratio: "9:16"`). Nhiều biến thể hook → `generate_video_batch`, rồi `jobs_wait`, rồi một lần `show_generation_by_ids`.
9. **Chấm điểm** bằng `virality_predictor` (action `create`, model `virality_predictor`, medias = job_id video). Sửa hook/nhịp theo điểm yếu rồi làm lại bản tốt nhất.
10. **Hoàn thiện**: nhạc trend (`tiktok_music_trending`), cắt nhịp trong Editing Room nếu cần, `upscale_video` nếu đăng bản đẹp. Đăng TikTok chỉ khi người dùng yêu cầu rõ.

## Công thức prompt (một shot)

```
[Kiểu máy quay/thiết bị] + [Chủ thể cụ thể, chi tiết không hoàn hảo] + [Hành động duy nhất, rõ ràng] +
[Bối cảnh đời thường cụ thể] + [Ánh sáng thực tế] + [Chuyển động camera] + [Âm thanh] + [Chi tiết "chống AI"]
```

Ví dụ:
> Handheld iPhone front-camera selfie video, vertical 9:16. A tired Vietnamese woman in her late 20s, messy bun, no makeup, slight under-eye shadows, oversized grey hoodie, sits in a cramped Hanoi apartment kitchen at night. She leans close to the lens and whispers "đừng ai mua cái này…" then turns the phone to show a tiny rice cooker overflowing with foam. Single warm ceiling bulb, mixed with cold blue light from the fridge. Slight hand shake, auto-exposure adjusting, minor focus hunting. Ambient fridge hum, her real breathy voice, quiet street motorbikes outside. Natural skin texture with pores, imperfect framing, no cinematic color grading.

## Quy tắc vàng cho độ chân thật

- **Một hành động mỗi shot.** Nhiều hành động = biến dạng tay/mặt. Cần nhiều cảnh → nhiều shot ngắn (4–6s) rồi ghép.
- **Nói "điện thoại", không nói "cinematic"** khi muốn UGC: `handheld phone footage`, `front camera`, `vlog`, `security camera`, `dashcam`, `Facetime screen recording`.
- **Thêm khuyết điểm**: rung tay, lệch khung, lấy nét chậm, phơi sáng tự chỉnh, da có lỗ chân lông, tóc rối, đồ vật bừa bộn, ánh sáng hỗn hợp.
- **Tránh từ làm "bóng AI"**: `cinematic, epic, ultra detailed, 8k, masterpiece, perfect, beautiful lighting, dramatic`.
- **Ánh sáng có nguồn cụ thể**: "đèn trần huỳnh quang", "nắng chiều qua rèm", "màn hình điện thoại hắt lên mặt" — không phải "beautiful lighting".
- **Bối cảnh địa phương cụ thể** (quán cóc vỉa hè, chợ, hẻm Sài Gòn, xe máy) → khán giả Việt tin hơn.
- **Lời thoại ngắn, tự nhiên**, có ngập ngừng ("ờ…", "khoan đã"), để trong ngoặc kép. Bật `generate_audio: true`.
- **Nhân vật xuyên suốt**: tạo ảnh nhân vật trước (`generate_image` hoặc AI Influencer / Soul), rồi dùng ảnh đó làm reference (role `image`; `start_image` khi cần mở đúng khung đó) cho mọi shot.
- **Độ dài**: 7–15s cho TikTok/Reels là vùng retention tốt nhất; ghép tối đa ~30s.

## Chọn model

| Nhu cầu | Model |
|---|---|
| Mặc định, text→video, ảnh reference, nhiều shot liên tục, có âm thanh | `auto` (Seedance 2.5) |
| Thử nhiều hook giá rẻ | Seedance 2.5 nháp 480p, hoặc `seedance_2_5_flash` |
| Rẻ, có audio, chấp nhận render chậm | `magi_2` |
| Chép chuyển động/điệu nhảy trend từ video mẫu sang nhân vật | `hf_mult_motion_control` (Genjutsu) |
| Nhép môi lên video có sẵn | `sync_so` |
| Video quảng cáo sản phẩm / UGC ads | `show_marketing_studio_v2` hoặc preset Marketing Studio |
| Hiệu ứng viral có sẵn | `get_presets` source `viral` / genjutsu-trending |

Luôn kiểm tra giới hạn bằng `models_explore` action `get` trước khi đặt `duration`/`resolution` lạ.

## Hook 3 giây đầu (chọn 1)

- Câu nói gây tò mò ngay khung 1: "Mình vừa phát hiện ra…", "Đừng làm điều này nếu…"
- Hình ảnh bất thường ngay lập tức (không fade-in, không logo).
- Bắt đầu giữa hành động (in medias res).
- Chữ trên màn hình (thêm khi edit, không nhờ model vẽ chữ — chữ AI hay lỗi).

## Phim dài nhiều đoạn (trên 30 giây)

1. Tạo **ảnh nhân vật** trước (`generate_image`, ảnh mặt thật làm reference, đúng trang phục), chọn ảnh giữ mặt tốt nhất.
2. Chia kịch bản thành các đoạn ≤30s. Mỗi đoạn dùng chung: ảnh nhân vật + 2 ảnh mặt gốc (role `image`), cùng một khối mô tả "phong cách + nhân vật" ở cuối prompt.
3. Sinh song song bằng `generate_video_batch` → `jobs_wait` → một lần `show_generation_by_ids`.
4. Muốn nối liền mạch hơn: lấy khung cuối đoạn trước (`hf_post.py lastframe`), tải lên, đưa vào đoạn sau với role `start_image` (sinh tuần tự, không song song được).
5. Hậu kỳ bằng `scripts/hf_post.py` (dưới).

## Công cụ Higgsfield hỗ trợ (gọi qua MCP)

| Việc | Công cụ |
|---|---|
| Nhân vật nhất quán lâu dài (nhiều video) | `soul_train_wizard` (train Soul từ 5–20 ảnh) hoặc `elements_create` (reference element) |
| Bảng nhân vật nhiều góc | `get_preset_instructions` preset `/character-sheet` |
| Nâng nét video | `upscale_video`; nâng cấp giữ nguyên từng cảnh lên 1080p: workflow `/higgsfield-enhance-video` |
| Nâng bản nháp Seedance 2.5 | `generate_video` với `draft_job_id` + `resolution` (báo giá trước) |
| Ghép/cắt, nhạc, phụ đề trên Higgsfield | workflow `/video-montage`, Editing Room (`open_editing_room`) |
| Hiệu ứng âm thanh (vó ngựa, trống, gió) | workflow `/sfx` |
| Lồng tiếng / đổi giọng | workflow `/dubbing`, `voice_change`, `generate_audio` (seed_audio) |
| Nhép môi theo giọng có sẵn | model `sync_so` |
| Chép chuyển động từ video mẫu | `hf_mult_motion_control` (Genjutsu) |
| Đổi vật/nhân vật trong video có sẵn | `hf_mult_replace_object` |
| Chấm điểm viral | `virality_predictor` |
| Nhạc trend, đăng TikTok | `tiktok_music_trending`, `tiktok_prepare_publish` (chỉ khi người dùng yêu cầu) |

Mọi công cụ tốn credit: báo giá → chờ đồng ý → mới sinh.

## Hậu kỳ tại chỗ: `scripts/hf_post.py` (chỉ cần ffmpeg, chạy CPU)

```
python3 hf_post.py contact phan*.mp4 -o soat.jpg -n 5     # lưới khung hình để soát lỗi mặt/tay/chữ
python3 hf_post.py lastframe phan1.mp4 -o last.png        # khung cuối -> start_image cho đoạn sau
python3 hf_post.py join phan1.mp4 phan2.mp4 -o noi.mp4 -t 0.8   # ghép, chuyển cảnh mờ cả hình + tiếng
python3 hf_post.py grade noi.mp4 -o final.mp4 --look warm --grain 5   # màu điện ảnh, hạt phim, -14 LUFS
python3 hf_post.py subs final.mp4 thoai.srt -o final_sub.mp4          # phụ đề tiếng Việt
```

Ghi chú: `--scale 1080` chỉ phóng to (lanczos), không thêm chi tiết như AI upscale; muốn nét thật thì dùng `upscale_video` của Higgsfield.

## An toàn & đạo đức (bắt buộc)

- Không tạo video giả mạo người thật/người nổi tiếng, không dùng mặt ai khi chưa có đồng ý.
- Không làm tin giả, cảnh báo giả, "bằng chứng" giả về sự kiện thật, hay đánh giá sản phẩm giả mạo như thật.
- Khuyên người dùng bật nhãn "AI-generated" của TikTok/Meta/YouTube — nền tảng có thể giảm phân phối hoặc gỡ nội dung AI không gắn nhãn.
- Mọi lần sinh tốn credit: báo giá và chờ người dùng đồng ý.
