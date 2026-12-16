# Bộ từ khoá "chống mùi AI"

Prompt nên viết bằng tiếng Anh (model hiểu tốt hơn); lời thoại có thể để tiếng Việt trong ngoặc kép.

## Thiết bị / kiểu quay
- `handheld iPhone footage, vertical 9:16`
- `front-facing selfie camera, arm's length`
- `shot on an old Android phone, slight compression artifacts`
- `CCTV security camera, high angle, timestamp-free`
- `dashcam footage, wide angle lens distortion`
- `GoPro chest mount POV`
- `screen recording of a video call`

## Chuyển động camera tự nhiên
- `slight hand shake`, `walking with the camera`, `quick whip pan to`, `camera bumps when she laughs`
- `auto-exposure adjusting when moving to the window`, `brief focus hunting`

## Da & người
- `natural skin texture, visible pores, slight blemishes, no retouching`
- `flyaway hairs`, `sweat on forehead`, `chipped nail polish`, `wrinkled t-shirt`
- `candid, unposed expression`, `looks away from camera mid-sentence`

## Ánh sáng có nguồn
- `single warm tungsten ceiling bulb`
- `harsh midday sun, hard shadows`
- `overcast flat daylight`
- `fluorescent office light with slight green tint`
- `phone screen glow on face in a dark room`
- `mixed warm and cool light sources`

## Bối cảnh Việt Nam
- `Hanoi street-side plastic stools`, `Saigon alley with tangled power lines`, `wet market stalls`
- `motorbikes passing in background`, `cramped tube house living room`, `rooftop with laundry drying`

## Âm thanh (khi generate_audio: true)
- `ambient room tone`, `distant motorbike traffic`, `fan whirring`, `real breathy voice, slight echo in small room`
- Tránh yêu cầu "epic music" — nhạc thêm sau bằng nhạc trend.

## Từ nên TRÁNH
`cinematic`, `epic`, `masterpiece`, `8k`, `ultra-detailed`, `hyperrealistic`, `perfect`, `flawless`, `stunning`, `dramatic lighting`, `studio lighting` (trừ khi muốn phong cách quảng cáo).

## Mẫu prompt nhiều shot (Seedance 2.5 hỗ trợ liên tục)

```
Shot 1 (0-3s): Handheld phone, close-up of a man's face in a dim garage, he whispers "nó lại chạy rồi"...
Shot 2 (3-7s): Whip pan to an old Cub motorbike starting by itself, headlight flickering...
Shot 3 (7-10s): Camera drops slightly as he steps back, nervous laugh, fluorescent light buzzing...
Same character, same location, continuous handheld phone footage, no cuts to cinematic angles.
```
