# video- (KimQ video pipelines on Muse)

Chạy các pipeline video KimQ trên VM Linux không GPU (Muse Secure VM, VPS, Docker).

| Pipeline | Lệnh | Repo |
|---|---|---|
| Top comment tiếng Việt (giọng vùng miền) | `kimq topcomment episodes/<id>.json` | viral-post---top-comment |
| Top comment tiếng Anh "Love Me" | `kimq loveme episodes/<id>.json` | viral-post---top-comment |
| Chat Zalo (cong-ty, sinh-vien, phong-van) | `kimq zalo <p> --scene f.txt` | social-media-simulator |
| Cào Threads | `kimq crawl posts` / `kimq crawl comments <url>` | top-comment |

## Cài đặt

```bash
git clone https://github.com/ThanaLamth/video-.git kimq-muse && cd kimq-muse
cp .env.example .env    # điền GH_TOKEN, APIFY_TOKEN, TG_*
bash setup.sh           # ~10–20 phút
kimq check              # phải ra READY
```

- `TG_SESSION_STRING`: chạy `python tools/export_tg_session.py` trên PC đang đăng nhập Telegram, dán kết quả vào `.env`. Chuỗi này có toàn quyền tài khoản, không chia sẻ.
- Gói private (giọng clone + nhạc + nền Minecraft) nằm ở release `private-v1` của repo private `viral-post---top-comment` (không để ở repo public này), `setup.sh` tự tải về `~/kimq-private`.
- Agent tự chạy: đọc `MUSE.md`.

## Tốc độ (CPU)

OmniVoice trên 4 luồng CPU: ~30–45 giây cho mỗi giây giọng. Video 60–90s ≈ 30–60 phút. Render/ghép ffmpeg vài phút.

## Lưu ý

- Font Linux: Segoe UI → Noto Sans, emoji → Noto Color Emoji (`fontconfig/99-kimq.conf`). Thẻ Threads trông hơi khác bản Windows.
- Giọng `vn-dialects` lấy từ ViMD (CC-BY-NC-ND): chỉ dùng nội bộ, không thương mại.
- Pipeline Zalo `game-non-la` cần game Nón Lá chạy ở `localhost:4900`, không đưa vào chạy tự động.