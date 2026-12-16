# Nâng video lên 4K trên máy của bạn (card NVIDIA 8GB)

Có 2 cách, từ dễ đến xịn nhất.

## Cách 1: Real-ESRGAN bằng script của repo (nhanh, dễ, khoảng 5–15 phút cho phim 2 phút)

**Windows**: mở PowerShell trong thư mục repo (đã `git clone`):
```powershell
# 1. Cài Python 3.12 từ python.org (tick "Add to PATH") và ffmpeg: winget install Gyan.FFmpeg
# 2. Cài PyTorch có CUDA và numpy
pip install torch --index-url https://download.pytorch.org/whl/cu128
pip install numpy
# 3. Tải 2 model (mỗi cái 4.9MB)
curl.exe -L -o realesr-general-x4v3.pth https://github.com/xinntao/Real-ESRGAN/releases/download/v0.2.5.0/realesr-general-x4v3.pth
curl.exe -L -o realesr-general-wdn-x4v3.pth https://github.com/xinntao/Real-ESRGAN/releases/download/v0.2.5.0/realesr-general-wdn-x4v3.pth
# 4. Nâng 4K (tự dùng GPU nếu có), rồi chỉnh màu và thêm hạt phim
python higgsfield-viral-realism/scripts/upscale_4k.py phim.mp4 -o phim_4k.mp4 `
  --model realesr-general-x4v3.pth --wdn realesr-general-wdn-x4v3.pth --denoise 0.4 --mix 0.6
python higgsfield-viral-realism/scripts/hf_post.py grade phim_4k.mp4 --look teal --grain 3 -o phim_4k_final.mp4
```
Kiểm tra GPU đã nhận chưa: `python -c "import torch; print(torch.cuda.is_available())"`, kết quả phải là `True`.
Script tự dùng half precision trên GPU nên 8GB là đủ.

## Cách 2: SeedVR2 trong ComfyUI (chi tiết thật nhất, chậm hơn)

1. Cài **ComfyUI Desktop** (comfy.org), mở **Manager → Custom Nodes**, tìm và cài `ComfyUI-SeedVR2_VideoUpscaler` (numz).
2. Với 8GB VRAM: chọn model **3B dạng GGUF (Q4/Q8)**, bật **BlockSwap** và **VAE tiling**, `batch_size` nhỏ (5–9 khung).
3. Đặt độ phân giải đích 2160, xử lý từng đoạn 10–20 giây để không tràn bộ nhớ.
4. Video AI vốn đã sạch thì SeedVR2 có thể làm quá nét. Nếu vậy, trộn với bản Real-ESRGAN hoặc giảm độ nét.

Ước tính trên card 8GB: Real-ESRGAN khoảng vài phút; SeedVR2 3B khoảng 30–90 phút cho 2 phút phim (tuỳ card).

## Để Claude làm thay trên máy bạn
Claude Desktop → **Settings → Claude Code → Remote Control** → bật và chọn một thư mục (ví dụ `Documents\Phim-AI`), rồi nhắn Claude "xong".
