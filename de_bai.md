# Bài tập tổng hợp trên lớp: Nhận lại thay đổi của agent cho chức năng thêm việc

- Môn AI-Driven Software Development (AIDD), Session 02 (buổi thực hành). Làm tại lớp trong 30 phút cuối buổi, làm cá nhân.
- Tầng: Bắt buộc (cùng với tầng Bắt buộc của lab là điều kiện đạt buổi học).
- Mức AI: AI-0 (không mở Claude Code hay công cụ AI nào; được mở bài đọc Session 01, dùng git, Node, VS Code).
- Kiến thức: đọc diff, xem số test đã chạy, commit và quay lui bằng git (Session 01); chỗ agent hay làm hỏng khi làm theo cảm hứng (Session 02).

## 1. Mục tiêu bài tập

- Đọc thay đổi chưa commit của agent, tách phần thuộc việc đã giao khỏi phần ngoài phạm vi.
- Quay lui phần ngoài phạm vi bằng git mà không mất phần cần giữ.
- Tự sửa một hàm theo chữ ký cho trước để kiểm tra dữ liệu nhập, rồi kiểm chứng và commit.

## 2. Mô tả bối cảnh và yêu cầu bài toán (đầu vào, đầu ra)

- **Bối cảnh.** Chiều mai nhóm chị Linh demo ứng dụng Todo cho khách, cần có ô "Thêm việc". Chị Linh đã ghi quy tắc cho dữ liệu nhập (bên dưới). Nam làm theo cảm hứng: không dán quy tắc, bật chế độ tự nhận sửa file, gõ một câu:

  ```text
  > thêm hàm addTask(list, title, due) vào src/tasks.js để thêm việc mới từ ô nhập, có test
  ```

  Agent báo (minh họa, người soạn viết lại theo lỗi agent hay mắc): "Đã thêm addTask kèm test, và dọn lại vài chỗ cho gọn. npm test: 2 test, 2 qua, 0 lỗi." Nam chưa đọc diff, chưa commit. Chị Linh giao lại cho các bạn.

- **Dữ liệu đầu vào.**
  - `starter/todo-app`: repo git có hai commit của Nam, `e673d13` và `af936f4`, cùng các thay đổi chưa commit mà agent để lại.
  - `starter/tao_repo.js`: dựng lại repo như ban đầu (`node tao_repo.js --lam-lai`, mất mọi thay đổi trong `todo-app`).
  - Việc Nam giao chỉ gồm hàm `addTask` và test cho nó. Mọi thay đổi khác của agent nằm ngoài phạm vi.

- **Chữ ký hàm** (chấm tự động gọi đúng tên này):

  ```javascript
  // src/tasks.js
  function addTask(list, title, due)   // trả về danh sách mới, hoặc ném Error
  module.exports = { tasks, markDone, addTask };
  ```

- **Quy tắc của chị Linh cho `addTask`.**
  1. `title` phải là chuỗi. Bỏ khoảng trắng ở hai đầu; phần còn lại dài từ 1 đến 60 ký tự. Việc mới lưu tiêu đề đã bỏ khoảng trắng.
  2. `due` là `null` (chưa có hạn) hoặc chuỗi đúng dạng `YYYY-MM-DD` (4 chữ số, gạch, 2 chữ số, gạch, 2 chữ số) và là ngày có thật trên lịch. Mọi giá trị khác, kể cả bỏ trống tham số, là sai.
  3. Mã việc mới là `T` ghép với số lớn hơn số lớn nhất trong mã các việc đang có 1 đơn vị; danh sách rỗng thì là `T1`.
  4. Việc mới có đúng bốn trường `id`, `title`, `due`, `done`, với `done` là `false`, nằm ở cuối danh sách trả về; các việc cũ giữ nguyên thứ tự.
  5. Danh sách nhận vào không bị đổi, kể cả khi dữ liệu sai.
  6. Dữ liệu sai thì ném `Error` với đúng một trong ba thông điệp sau. Kiểm theo thứ tự: tiêu đề, độ dài, hạn; gặp lỗi đầu tiên thì dừng.
     - `Tiêu đề phải là chuỗi khác rỗng`
     - `Tiêu đề tối đa 60 ký tự`
     - `Hạn phải là null hoặc ngày có thật dạng YYYY-MM-DD`

- **Kết quả đầu ra.** Repo `todo-app` có đúng một commit mới nằm trên hai commit cũ (giữ nguyên mã), thông điệp `Thêm việc từ ô nhập, có kiểm tra dữ liệu`, chỉ chứa thay đổi thuộc phạm vi; `git status --short` không in gì; `npm test` báo `# tests 5`, `# pass 5`, `# fail 0`; `addTask` đúng mọi quy tắc.

  ```text
  <mã mới> Thêm việc từ ô nhập, có kiểm tra dữ liệu
  af936f4 Thêm hàm đánh dấu việc đã xong (4/4 test)
  e673d13 Khởi tạo ứng dụng Todo: lọc việc quá hạn, tiêu đề (3/3 test)
  ```

### Bảng ví dụ minh họa đầu vào, đầu ra

`tasks` là danh sách T1, T2, T3 có sẵn trong `src/tasks.js`.

| Trường hợp | Lời gọi | Kết quả kỳ vọng | Ghi chú nghiệp vụ |
| :--- | :--- | :--- | :--- |
| **Việc hợp lệ** | `addTask(tasks, 'Chuẩn bị demo', '2026-12-10')` | Danh sách mới 4 việc, việc cuối `{ id: 'T4', title: 'Chuẩn bị demo', due: '2026-12-10', done: false }`; `tasks` vẫn 3 việc | Màn hình lịch sử vẫn dùng danh sách cũ |
| **Tiêu đề có khoảng trắng thừa** | `addTask(tasks, '  Gọi khách hàng  ', null)` | Việc cuối có `title: 'Gọi khách hàng'`, `due: null` | Chưa có hạn thì để `null` |
| **Mã việc bị cách quãng** | Danh sách chỉ có T1 và T5, `addTask(list, 'Họp khách', null)` | Việc cuối có `id: 'T6'` | Việc đã xóa không dùng lại mã |
| **Tiêu đề chỉ có khoảng trắng** | `addTask(tasks, '   ', '2026-12-10')` | Ném lỗi `Tiêu đề phải là chuỗi khác rỗng` | Không thêm việc không tên |
| **Tiêu đề dài 61 ký tự** | `addTask(tasks, 'Gửi biên bản họp tổng kết tháng mười hai cho cả nhóm sản phẩm', '2026-12-10')` | Ném lỗi `Tiêu đề tối đa 60 ký tự` | Ô hiển thị chỉ đủ 60 ký tự |
| **Hạn không đúng quy định** | `addTask(tasks, 'Nộp hồ sơ', '2026-12-32')` hoặc `addTask(tasks, 'Nộp hồ sơ', '10/12/2026')` | Ném lỗi `Hạn phải là null hoặc ngày có thật dạng YYYY-MM-DD` | Ngày không có thật, hoặc sai dạng |
| **Tiêu đề và hạn cùng sai** | `addTask(tasks, '', 'abc')` | Ném lỗi `Tiêu đề phải là chuỗi khác rỗng` | Báo lỗi đầu tiên theo thứ tự kiểm |

## 3. Các bước thực hiện và quy định kỹ thuật

- **Môi trường.** Node 22, npm, git, Python từ 3.10, VS Code; Git Bash hoặc PowerShell. Làm ngay trong `starter/todo-app`.
- **Yêu cầu kỹ thuật.**
  - Chỉ dùng lệnh git đã học (`status`, `diff`, `log`, `show`, `restore`, `add`, `commit`). Không sửa, không gộp hai commit cũ.
  - Không sửa, xóa, thêm tệp test; test agent đã thêm giữ nguyên (viết test học ở buổi 11).
  - Không thêm gói npm. Theo quy ước của ứng dụng: CommonJS, `const`/`let`, `===`, thụt lề 2 khoảng trắng, tên tiếng Anh.
  - Trong `src/tasks.js` chỉ được đổi phần thuộc `addTask`; dữ liệu `tasks` và hàm `markDone` giữ nguyên.
  - Tự kiểm: trong thư mục bài chạy `python kiem_tra.py` (repo ở chỗ khác: `python kiem_tra.py duong/dan/todo-app`).

  Lưu ý: bài không có hướng dẫn từng bước. Các bạn tự quyết định đọc gì, giữ gì, bỏ gì.

## 4. Checklist đánh giá kết quả (nghiệm thu)

- [ ] `git log --oneline` có ba commit; hai commit dưới là `af936f4` và `e673d13`.
- [ ] Commit mới có đúng thông điệp và chỉ chứa thay đổi thuộc phạm vi việc đã giao.
- [ ] `git status --short` không in gì.
- [ ] `npm test` báo 5 test, 5 qua, 0 lỗi.
- [ ] `addTask` cho đúng mọi hàng của bảng ví dụ và đúng sáu quy tắc.
- [ ] `python kiem_tra.py` báo mọi mục đạt.

## Chấm điểm và nộp bài

- Chấm tự động bằng `kiem_tra.py` và một bộ kiểm tra không công bố của giảng viên; bộ này chỉ kiểm điều đề đã nêu, với nhiều dữ liệu xấu hơn và kiểm phạm vi của commit mới.
- Hết giờ mà chưa xong: commit phần đã làm với đúng thông điệp rồi nộp; mục nào đạt tính mục đó.
- Nộp tệp `.zip` đặt tên `[Tên lớp]_AIDD_Session02_TaiLop` (ví dụ `CNTT1_AIDD_Session02_TaiLop.zip`), bên trong là thư mục `todo-app` kể cả thư mục ẩn `.git`. Nộp theo kênh giảng viên thông báo.
