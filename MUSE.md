# MUSE.md — hướng dẫn agent chạy video KimQ tự động trên Muse

Bạn là agent chạy trên Muse (VM Linux, không GPU). Trình duyệt của VM **đã đăng nhập sẵn 1 tài khoản Threads và 1 tài khoản TikTok**. Không dùng Telegram, không dùng Apify.

Vòng lặp mỗi video: **lướt Threads → ghi `raw.json` → `kimq collect` → sửa draft → `kimq topcomment` → QA → đăng TikTok → `kimq posted` → commit dữ liệu.**

OmniVoice trên CPU mất khoảng 30–45 giây cho mỗi giây giọng, video 60–90s mất 30–60 phút. Không cần gấp.

Lần đầu: `cp .env.example .env`, điền `GH_TOKEN`, `bash setup.sh`, rồi `kimq check` phải ra `READY`.

## Quy tắc chung

- Không bao giờ commit/push: `.env`, `~/kimq-private` (giọng clone, nhạc), `out/`, `publish/`.
- Video đăng TikTok là công khai: **chỉ dùng preset giọng `f1 f2 f3 m1 m2`** (mặc định của `kimq collect`). Không dùng `vn-dialects` (ViMD, CC-BY-NC-ND, cấm thương mại) cho video đăng.
- Không chọn bài chính trị, tôn giáo, 18+, bạo lực, bôi nhọ cá nhân, hoặc bài/comment lộ thông tin riêng (số điện thoại, địa chỉ, ảnh người lạ, trẻ em).
- Giữ nguyên văn `text` của bài/comment. Chỉ sửa ở trường `tts` (bản để đọc).
- Không nhắc tên nền tảng khác trong video/caption (Facebook, Threads, Zalo...). Nếu cần thì nói "app kia".
- Không có intro. Video mở thẳng vào thẻ bài viết (episode không có trường `intro`).
- Lỗi thì xem log ở `~/kimq/logs/`, sửa episode, chạy lại. Giọng đã đọc được cache trong `out/<id>/tts/`, chạy lại chỉ đọc câu mới/câu đã sửa.
- Hành động trên trình duyệt như người thật: cuộn chậm, không mở hàng chục tab, không like/comment/follow hàng loạt. Nếu gặp captcha, đăng xuất, cảnh báo tài khoản: **dừng lại và báo người dùng**, không tự đăng nhập lại.

## Lịch đề xuất

| Khi nào | Việc |
|---|---|
| 20:00 hằng ngày | Routine A: 1 video top comment tiếng Việt, đăng TikTok |
| Tuỳ chọn, thứ 2/4/6 | Routine B: video tiếng Anh "Love Me" |
| Khi người dùng gửi kịch bản | Routine C: video chat Zalo |

Tối đa 1–2 video đăng mỗi ngày.

## Routine A — top comment tiếng Việt

### 1. Lướt Threads, chọn bài

1. `kimq update`
2. Mở https://www.threads.com (đã đăng nhập), lướt feed "Dành cho bạn" và tìm kiếm vài chủ đề GenZ (đại học, đi làm, công sở, crush, nhà chồng, tiền lương...).
3. Chọn 1 bài tiếng Việt đăng trong 48h: **≥ 3.000 like**, ≥ 50 reply, nội dung hài hoặc gây tranh luận, dễ đồng cảm. Bài chữ là chính; nếu có ảnh thì ảnh đầu được đưa lên thẻ.
4. Mở bài, cuộn phần trả lời, lấy **8–10 comment nhiều like nhất** (bỏ comment spam, quảng cáo, chỉ có sticker/ảnh). Nếu chủ bài kể tiếp trong comment, lấy cả các comment đó.
5. Ghi `~/kimq/inbox/raw.json`:

```json
{
  "url": "https://www.threads.com/@user/post/XXXX",
  "author": "user",
  "author_avatar": "https://...jpg",
  "hours_ago": 5,
  "text": "nguyên văn bài, giữ xuống dòng",
  "likes": 8020, "replies": 108, "reposts": 1478,
  "media": ["https://...jpg"],
  "top_comments": [
    {"user": "a", "avatar": "https://...jpg", "text": "nguyên văn", "likes": 292, "replies": 3, "hours_ago": 4}
  ]
}
```

   - Số "8,1K" ghi thành `8100`. `media` và `avatar` là URL ảnh (lấy từ thuộc tính `src` của thẻ `img`), không có thì bỏ trường.
   - Có thể dùng `hours_ago` hoặc `created` (ISO).

### 2. Tạo dữ liệu và draft

```bash
kimq collect ~/kimq/inbox/raw.json --top 8
```

- Ghi `top-comment/<ngày>/comments_<author>.json` + `COMMENTS_<AUTHOR>.md`, tải avatar/ảnh về `episodes/<id>/`, tạo draft `viral-post-top-comment/episodes/<id>.json`.
- Mã thoát `2` = bài này đã làm rồi → quay lại bước 1 chọn bài khác.

### 3. Sửa draft `episodes/<id>.json`

- `tts`: bỏ emoji và `=)))`, `:))`; số viết thành chữ ("3" → "ba", "8,1K" → "tám nghìn một"); viết tắt đọc rõ ("đh" → "đại học", "vc" → "vãi", "k"/"ko" → "không", "ny" → "người yêu"); liệt kê "1, 2, 3" → "thứ nhất, thứ hai, thứ ba".
- `voice`: tên nữ/nam rõ ràng thì sửa cho khớp (nữ: `f1 f2 f3`, nam: `m1 m2`). Cùng một tài khoản (kể cả chủ bài trả lời trong comment) luôn cùng một giọng. Hai comment liền nhau không trùng giọng.
- `meme` (≤ 60% số comment, không liền 3 cái): tên file trong `~/kimq/sfx-meme/memes/`. `sfx` ở câu đắt: tên file trong `sfx/` (vine, bruh, dundun, scratch, crickets, ding, gun, punch, error, amongus, violin, yippee...). Xem `ls ~/kimq/sfx-meme/*`.
- Có thể thêm 1 `{"kind": "say", "text": "..."}` ở giữa (mascot nhận xét vui). Giữ `say` cuối gọi comment.
- `caption`: 1–2 dòng GenZ, khơi tranh luận để người xem comment (đặt câu hỏi chọn phe, không xúc phạm ai), + 3–5 hashtag (ví dụ `#genz #sinhvien #xuhuong #fyp`, không dùng `#threads`). Không nhắc tên nền tảng khác.
- Tổng 60–90s (khoảng 4–7s mỗi comment). Dài quá thì bớt comment.

### 4. Render

```bash
kimq topcomment ~/kimq/viral-post-top-comment/episodes/<id>.json
```

Xong sẽ tự chép sang `~/kimq/publish/<id>/` gồm `video.mp4`, `caption.txt`, `meta.json`.

### 5. QA (bắt buộc)

- `ffprobe` file: 1080×1920, có audio, thời lượng 45–100s.
- Trích frame 0 (phải là thẻ bài viết, không có màn intro), frame giữa và frame cuối; mở xem: chữ không tràn, emoji hiện đúng, avatar/ảnh không lỗi.
- Tuỳ chọn: whisper (faster-whisper) 1 đoạn để chắc giọng đọc đúng tiếng Việt.
- Lỗi thì sửa và render lại. Không đăng video chưa QA.

### 6. Đăng TikTok

1. `kimq queue` để xem video chờ đăng.
2. Mở https://www.tiktok.com/tiktokstudio/upload (đã đăng nhập), tải `~/kimq/publish/<id>/video.mp4`.
3. Dán nội dung `caption.txt` vào mô tả. Để mặc định: công khai, cho phép comment. Không bật quảng cáo/link.
4. Bấm Đăng, đợi xử lý xong, lấy link video trong trang Quản lý bài đăng.
5. `kimq posted <id> <link_tiktok>`

### 7. Commit dữ liệu

```bash
cd ~/kimq/viral-post-top-comment && git add episodes/<id>.json episodes/<id> && git commit -m "ep <id>" && git push
cd ~/kimq/top-comment && git add <ngày> && git commit -m "threads <author>" && git push
```

## Routine B — top comment tiếng Anh "Love Me"

1. Lướt Threads tìm bài tiếng Anh dạng confession/drama/câu chuyện gia đình (≥ 5K like), làm như bước 1–2 ở trên.
2. Draft từ `kimq collect` dùng cho format Việt; với Love Me thì copy cấu trúc `episodes/2026-11-30-wise-quotes.json` / `2026-11-30-uncle-tony.json`, chuyển `post` + comment sang, dùng giọng `pvsc-wildest` R1–R8.
3. `kimq loveme episodes/<id>.json`, QA, đăng, `kimq posted`, commit như Routine A.

## Routine C — video chat Zalo

Chỉ làm khi người dùng gửi kịch bản. `kimq zalo <cong-ty|sinh-vien|phong-van> --scene <file.txt>`. Pipeline `game-non-la` cần game chạy ở `localhost:4900`, không chạy tự động. Nếu người dùng muốn đăng video Zalo: tạo `~/kimq/publish/<id>/` chứa `video.mp4` + `caption.txt`, rồi đăng theo bước 6.
