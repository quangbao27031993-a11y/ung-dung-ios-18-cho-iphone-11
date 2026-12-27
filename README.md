# Ứng dụng iOS 18 cho iPhone 11

Bốn ứng dụng web nhỏ, mở bằng Safari và thêm được ra màn hình chính. Không cần bước build.

| Thư mục | Ứng dụng |
|---|---|
| `cong-viec/` | Sổ việc: kế hoạch ngày, checklist mẫu, việc quá hạn |
| `nhac/` | Nhạc theo yêu cầu: 9 bản không lời, tệp trong máy, liên kết YouTube |
| `gio-cua-con/` | Bấm giờ, thưởng phút, biểu đồ 7 ngày |
| `hinh-nen/` | Tạo hình nền màn hình khoá 828 × 1792 có lịch âm dương |

`index.html` là trang chọn ứng dụng. `sw.js` giữ bản lưu để mở khi mất mạng (trừ tệp nhạc).

Dữ liệu nhập chỉ lưu trong trình duyệt của người dùng, không nằm trong kho này. Đừng đưa thông tin khách hàng vào kho.

## Chạy thử

    python3 -m http.server 8000

## Công cụ

- `cong-cu/soan-nhac.py` tạo tệp MIDI trong `mid/` (cần `mido`), sau đó dựng MP3 bằng FluidSynth, bộ tiếng FluidR3 GM và ffmpeg.
- `cong-cu/ve-bieu-tuong.js` vẽ biểu tượng (cần Playwright).
