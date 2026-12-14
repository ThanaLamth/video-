# video- (KimQ video pipelines on Muse)

Chạy các pipeline video KimQ trên VM Linux không GPU (Muse). Agent tự lướt Threads (tài khoản đăng nhập sẵn), thu thập bài + top comment viral, render video, rồi đăng TikTok kèm caption. Không cần Telegram, không cần Apify.

```
lướt Threads -> raw.json -> kimq collect -> sửa draft -> kimq topcomment -> QA -> đăng TikTok -> kimq posted
```

| Pipeline | Lệnh | Repo |
|---|---|---|
| Lưu bài Threads + top comment, tạo draft | `kimq collect raw.json` | top-comment, viral-post---top-comment |
| Top comment tiếng Việt (không intro) | `kimq topcomment episodes/<id>.json` | viral-post---top-comment |
| Top comment tiếng Anh "Love Me" | `kimq loveme episodes/<id>.json` | viral-post---top-comment |
| Chat Zalo (cong-ty, sinh-vien, phong-van) | `kimq zalo <p> --scene f.txt` | social-media-simulator |
| Hàng chờ đăng | `kimq queue`, `kimq posted <id> <url>` | (local) |

## Cài đặt

```bash
git clone https://github.com/ThanaLamth/video-.git kimq-muse && cd kimq-muse
cp .env.example .env    # điền GH_TOKEN (đọc được các repo private)
bash setup.sh           # ~10-20 phút
kimq check              # phải ra READY
```

- Gói private (giọng clone + nhạc + nền Minecraft) nằm ở release `private-v1` của repo private `viral-post---top-comment`, `setup.sh` tự tải về `~/kimq-private`.
- Agent tự chạy: đọc `MUSE.md`.

## Đầu ra

`kimq topcomment`/`kimq loveme` xong tự chép vào `~/kimq/publish/<id>/`:

- `video.mp4` 1080×1920, mở thẳng vào thẻ bài viết.
- `caption.txt` caption + hashtag để dán khi đăng TikTok.
- `meta.json` id, link bài gốc.

Đã đăng thì `kimq posted <id> <link>` ghi vào `publish/posted.jsonl`. `kimq collect` tự bỏ qua bài đã làm (mã thoát 2).

## Tốc độ (CPU)

OmniVoice trên 4 luồng CPU: ~30-45 giây cho mỗi giây giọng. Video 60-90s ≈ 30-60 phút. Render/ghép ffmpeg vài phút.

## Lưu ý

- Font Linux: Segoe UI → Noto Sans, emoji → Noto Color Emoji (`fontconfig/99-kimq.conf`). Thẻ Threads trông hơi khác bản Windows.
- Video đăng công khai chỉ dùng preset giọng `f1 f2 f3 m1 m2`. Giọng `vn-dialects` lấy từ ViMD (CC-BY-NC-ND): chỉ dùng nội bộ, không thương mại.
- Tự động hoá Threads/TikTok có thể bị phát hiện là bot: đăng tối đa 1-2 video/ngày, gặp captcha hoặc cảnh báo thì dừng.
- Pipeline Zalo `game-non-la` cần game Nón Lá chạy ở `localhost:4900`, không đưa vào chạy tự động.
