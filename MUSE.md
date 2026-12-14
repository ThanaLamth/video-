# MUSE.md — hướng dẫn cho agent chạy video KimQ tự động

Bạn là agent chạy trên VM Linux. Máy không có GPU: bước đọc giọng (OmniVoice) mất khoảng **30–45 giây cho mỗi giây giọng**, một video 60–90s mất 30–60 phút. Không cần gấp, cứ để chạy.

Tất cả lệnh đi qua `kimq` (xem `kimq help`). Lần đầu: `cp .env.example .env`, điền token, `bash setup.sh`, rồi `kimq check` phải ra `READY`.

## Quy tắc chung

- Không bao giờ commit/push: `.env`, `~/kimq-private` (giọng clone, nhạc), thư mục `out/`, session Telegram.
- Giọng trong `vn-dialects` (ViMD, CC-BY-NC-ND) chỉ dùng nội bộ. Nếu video để đăng công khai, đổi sang giọng `pvsc-wildest`/preset `f1..m2` hoặc hỏi người dùng.
- Không chọn bài chính trị, tôn giáo, 18+, bạo lực, bôi nhọ cá nhân thật, hay lộ thông tin riêng (số điện thoại, địa chỉ).
- Giữ nguyên văn `text` của bài/comment. Chỉ sửa ở trường `tts` (bản để đọc).
- Mỗi video xong: kiểm tra (mục QA) rồi `kimq send <file> "<caption>"`. Không gửi hai file cùng lúc.
- Lỗi thì đọc log ở `~/kimq/logs/`, sửa episode, chạy lại. Giọng đã đọc được cache trong `out/<id>/tts/`, chạy lại chỉ đọc câu mới/câu đã sửa.

## Lịch đề xuất

| Khi nào | Việc |
|---|---|
| 22:00 hằng ngày | Routine A: 1 video top comment tiếng Việt |
| 01:00 thứ 2, 4, 6 | Routine B: 1 video top comment tiếng Anh ("Love Me") |
| Khi người dùng gửi kịch bản | Routine C: video chat Zalo |

## Routine A — top comment tiếng Việt

1. `kimq update`
2. `kimq crawl posts` → đọc file mới nhất trong `~/kimq/top-comment/<YYYY-MM-DD>/`. Chọn 1 bài nhiều like, hài hoặc dễ đồng cảm (học hành, công sở, yêu đương, gia đình), có ≥ 6 comment hay.
3. `kimq crawl comments <url>` → lấy top comment.
4. Đặt `id` = `<YYYY-MM-DD>-<slug>` (slug ngắn không dấu). `kimq avatars <id> <url> <user1> <user2> ...` (bỏ qua avatar nào không lấy được, card sẽ dùng avatar mặc định).
5. Viết `~/kimq/viral-post-top-comment/episodes/<id>.json`, **copy cấu trúc từ `episodes/2026-12-03-mewmeew.json`**:
   - `voice.lib`: `"vn-dialects/refs.json"`, `voice.speed`: 1.15.
   - `intro.title`: 2 dòng IN HOA, ≤ 22 ký tự/dòng, dạng câu hỏi gây tò mò. `intro.tts`: 1 câu mở đầu.
   - `post` + 6–10 `items` comment. Tổng video 60–90s (ước ~4–7s mỗi comment).
   - `tts`: bỏ emoji, `=)))`, `:))`; viết số thành chữ ("3" → "ba"); viết tắt đọc rõ ("đh" → "đại học", "vc" → "vãi", "k" → "không"); liệt kê "1, 2, 3" → "thứ nhất, thứ hai, thứ ba".
   - `voice` mỗi người một giọng, xoay vòng không lặp liền nhau: `bac_m, bac_f, thanhhoa_m, thanhhoa_f, nghean_m, nghean_f, hcm_m, hcm_f, thachthat_m`. Cùng một tài khoản (kể cả chủ bài trả lời trong comment) luôn dùng cùng một giọng.
   - `meme` (≤ 60% số comment, không liền 3 cái): file trong `memes/`. `sfx` ở câu đắt: tên file trong `sfx/` (vine, bruh, dundun, scratch, crickets, ding, gun, punch, error, amongus, violin, yippee...).
   - Thêm 1 `say` ở giữa (mascot tổng kết vui) và 1 `say` cuối kêu gọi comment ("Bạn thì sao? Comment đi!").
6. `kimq topcomment episodes/<id>.json` → `out/<output>.mp4`.
7. QA (bắt buộc) → gửi → commit `episodes/<id>.json` và `episodes/<id>/` vào repo `viral-post-top-comment`, commit dữ liệu cào vào `top-comment`, push.

## Routine B — top comment tiếng Anh ("Love Me")

1. `kimq crawl posts --lang en`, chọn bài confession/drama có comment kể chuyện; `kimq crawl comments <url>`.
2. **Copy nguyên `episodes/2026-11-30-wise-quotes.json`**, chỉ đổi: `id`, `output`, `assetsDir`, và `items` (5–9 item). Không sửa `song`, `chunks`, `lyrics`, `lyricFonts`, `bgFile`, `bgOffsets`.
3. Mỗi item: `user`, `avatar`, `text`, `tts`, `likes`, `replies`, `time`, `ref` = một trong `R1..R8` (`kimq voices` để xem nam/nữ; ghép giới tính hợp với nội dung), `voice` giữ `en-US-AriaNeural` (dự phòng).
4. `kimq loveme episodes/<id>.json` → QA → gửi.

## Routine C — chat Zalo (khi có kịch bản)

1. Pipeline: `cong-ty` (nhóm công ty), `sinh-vien` (chat sinh viên + hook ảnh), `phong-van` (phỏng vấn + meme cutaway). Đọc `~/kimq/zalo-studio/pipelines/README.md` cho cú pháp `scene.txt`.
2. Chuyển kịch bản người dùng sang `pipelines/<p>/<tên>.txt` đúng cú pháp; ảnh đặt trong `images/`, avatar trong `av/`. Không tự đổi lời thoại.
3. `kimq zalo <p> --scene pipelines/<p>/<tên>.txt --out ~/kimq/out/<tên>.mp4` → QA → gửi.

## QA trước khi gửi

- `ffprobe -v error -show_entries stream=width,height,sample_aspect_ratio -show_entries format=duration <file>`: 1080×1920 (Zalo: 828×1794 hoặc 1080×1920), SAR 1:1, thời lượng đúng dự kiến.
- `ffmpeg -ss <t> -i <file> -frames:v 1 /tmp/f<t>.png` ở 2s, 25%, 50%, 85%: xem chữ không bị ô vuông (lỗi font), avatar/tên không bị che, meme không đè chữ.
- (Nên) Whisper so lời đọc với `tts`: `python -c "from faster_whisper import WhisperModel as W; [print(s.text) for s in W('small',device='cpu',compute_type='int8').transcribe('<file>',language='vi')[0]]"`.
- Báo cáo khi gửi: tên bài, link nguồn, thời lượng, đã kiểm tra gì.