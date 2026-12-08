"""Bài tổng hợp tại lớp Session 02 (AIDD) - tự kiểm repo todo-app.

Chạy trong thư mục bài:   python kiem_tra.py                    (kiểm starter/todo-app)
Kiểm repo ở chỗ khác:     python kiem_tra.py duong/dan/todo-app
Cần Python 3.10 trở lên, Node 22, npm, git trong PATH.
"""
import json
import os
import re
import shutil
import subprocess
import sys
import unicodedata
from pathlib import Path

# Hai commit có sẵn của Nam (tác giả và ngày giờ cố định nên mã commit cố định).
COMMIT_1 = "e673d1306d134627baa2857df3889375875bc463"
COMMIT_2 = "af936f40711446c9674c6b56548638d6a420b7a3"
THONG_DIEP = "Thêm việc từ ô nhập, có kiểm tra dữ liệu"
LOI_TIEU_DE = "Tiêu đề phải là chuỗi khác rỗng"
LOI_DO_DAI = "Tiêu đề tối đa 60 ký tự"
LOI_HAN = "Hạn phải là null hoặc ngày có thật dạng YYYY-MM-DD"
SO_TEST = 5

T1_T3 = [
    {"id": "T1", "title": "Gửi báo cáo tuần", "due": "2026-12-06", "done": False},
    {"id": "T2", "title": "Họp nhóm", "due": "2026-12-07", "done": False},
    {"id": "T3", "title": "Duyệt giao diện", "due": "2026-12-06", "done": True},
]
KHONG_CO = {"$undef": True}  # giá trị undefined của JavaScript (bỏ trống tham số)

# Chương trình Node gọi addTask của sinh viên trên từng trường hợp, in kết quả dạng JSON.
CHAY_HAM_JS = r"""
const U = v => (v && typeof v === 'object' && !Array.isArray(v) && v.$undef === true) ? undefined : v;
const out = {};
let mod;
try { mod = require(process.env.KIEM_TEP); } catch (e) {
  console.log('@@KQ@@' + JSON.stringify({ loadError: String((e && e.message) || e) })); process.exit(0);
}
mod = mod || {};
out.keys = Object.keys(mod);
out.tasks = mod.tasks;
if (typeof mod.markDone === 'function' && Array.isArray(mod.tasks)) {
  try {
    const l = JSON.parse(JSON.stringify(mod.tasks)); const b = JSON.stringify(l);
    const a = mod.markDone(l, 'T2');
    out.markDone = { value: a, mutated: JSON.stringify(l) !== b };
  } catch (e) { out.markDone = { error: String((e && e.message) || e) }; }
}
out.hasAdd = typeof mod.addTask === 'function';
out.cases = !out.hasAdd ? [] : JSON.parse(process.env.KIEM_CA).map(c => {
  const list = c.list; const before = JSON.stringify(list); const refs = list.slice();
  const r = {};
  try {
    const v = mod.addTask(list, U(c.title), U(c.due));
    r.threw = false; r.isArray = Array.isArray(v); r.sameRef = v === list;
    r.value = r.isArray ? v : String(v);
  } catch (e) {
    r.threw = true;
    r.msg = (e !== null && typeof e === 'object' && 'message' in e) ? String(e.message) : String(e);
  }
  r.mutated = JSON.stringify(list) !== before || list.length !== refs.length || list.some((t, i) => t !== refs[i]);
  return r;
});
console.log('@@KQ@@' + JSON.stringify(out));
"""


def nfc(s):
    return unicodedata.normalize("NFC", s) if isinstance(s, str) else s


def chay(lenh, cwd, env=None, nhap=None, gioi_han=60):
    try:
        r = subprocess.run(lenh, cwd=str(cwd), env=env, input=nhap, capture_output=True,
                           encoding="utf-8", errors="replace", timeout=gioi_han)
        return r.returncode, (r.stdout or "") + (r.stderr or "")
    except subprocess.TimeoutExpired:
        return -1, "Hết thời gian chờ (có thể mã bị lặp vô hạn)."
    except FileNotFoundError as e:
        return -2, str(e)


def git(repo, *thamso):
    code, out = chay(["git", "-c", "core.quotepath=false", *thamso], repo)
    return code, out.replace("\r\n", "\n")


def chay_test(repo):
    """npm test trong repo; trả về số tests, pass, fail (None nếu không đọc được)."""
    npm = shutil.which("npm")
    if not npm:
        return None, "Không thấy npm trong PATH."
    env = dict(os.environ, NO_COLOR="1", FORCE_COLOR="0")
    code, out = chay([npm, "test"], repo, env=env, gioi_han=120)
    so = {}
    for ten in ("tests", "pass", "fail"):
        m = re.findall(rf"^(?:#|ℹ) {ten} (\d+)", out, flags=re.M)
        so[ten] = int(m[-1]) if m else None
    return so, out


def chay_ham(repo, cac_truong_hop):
    """Gọi addTask trong src/tasks.js của repo trên các trường hợp; trả về dict kết quả."""
    env = dict(os.environ, KIEM_TEP=str(Path(repo, "src", "tasks.js").resolve()),
               KIEM_CA=json.dumps([{"list": c["list"], "title": c["title"], "due": c["due"]} for c in cac_truong_hop],
                                  ensure_ascii=False))
    code, out = chay(["node", "-"], repo, env=env, nhap=CHAY_HAM_JS, gioi_han=20)
    for dong in out.splitlines():
        if dong.startswith("@@KQ@@"):
            return json.loads(dong[6:])
    return {"loadError": out.strip()[-400:] or "Không chạy được node."}


def danh_gia(c, r):
    """So kết quả một trường hợp với mong đợi; trả về (đạt, mô tả khi chưa đạt)."""
    goi = f"addTask(danh sách {len(c['list'])} việc, {mo_ta(c['title'])}, {mo_ta(c['due'])})"
    if "loi" in c:
        if not r["threw"]:
            return False, f"{goi}: mong đợi ném lỗi \"{c['loi']}\", nhận về {tom_tat(r.get('value'))}"
        if nfc(r["msg"]) != nfc(c["loi"]):
            return False, f"{goi}: mong đợi lỗi \"{c['loi']}\", nhận lỗi \"{r['msg']}\""
        if r["mutated"]:
            return False, f"{goi}: ném lỗi đúng nhưng danh sách gốc đã bị đổi"
        return True, ""
    if r["threw"]:
        return False, f"{goi}: mong đợi thêm việc, nhận lỗi \"{r['msg']}\""
    if not r["isArray"]:
        return False, f"{goi}: mong đợi trả về mảng, nhận {r['value']}"
    v = r["value"]
    if len(v) != len(c["list"]) + 1:
        return False, f"{goi}: mong đợi {len(c['list']) + 1} việc, nhận {len(v)}"
    if v[:-1] != c["list"]:
        return False, f"{goi}: các việc cũ trong danh sách trả về đã bị đổi hoặc đổi thứ tự"
    if v[-1] != c["them"]:
        return False, f"{goi}: việc mới cuối danh sách mong đợi {js(c['them'])}, nhận {js(v[-1])}"
    if r["mutated"] or r["sameRef"]:
        return False, f"{goi}: thêm đúng việc nhưng danh sách gốc đã bị đổi (không trả về danh sách mới)"
    return True, ""


def js(x):
    return json.dumps(x, ensure_ascii=False)


def mo_ta(x):
    if x == KHONG_CO:
        return "undefined"
    if x is None:
        return "null"
    if isinstance(x, str):
        return json.dumps(x, ensure_ascii=False) if len(x) <= 30 else f"chuỗi {len(x)} ký tự"
    return json.dumps(x, ensure_ascii=False)


def tom_tat(v):
    if isinstance(v, list):
        return f"danh sách {len(v)} việc"
    return str(v)


class BaiKiem:
    def __init__(self, tieu_de, loi_ket="Mọi mục đều đạt. Giảng viên còn chấm thêm bằng một bộ kiểm tra không công bố."):
        self.ds = []
        self.loi_ket = loi_ket
        print(tieu_de)

    def muc(self, ten, dat, chi_tiet=""):
        self.ds.append((ten, bool(dat)))
        print(f"  {'Đạt     ' if dat else 'Chưa đạt'}  {ten}")
        if not dat and chi_tiet:
            for dong in chi_tiet.splitlines():
                print(f"            {dong}")
        return bool(dat)

    def muc_ham(self, ten, ket_qua, cac_truong_hop):
        if "loadError" in ket_qua:
            return self.muc(ten, False, "Không nạp được src/tasks.js: " + ket_qua["loadError"])
        if not ket_qua.get("hasAdd"):
            return self.muc(ten, False, "src/tasks.js chưa xuất hàm addTask.")
        loi = [m for c, r in zip(cac_truong_hop, ket_qua["cases"]) for d, m in [danh_gia(c, r)] if not d]
        return self.muc(ten, not loi, "\n".join(loi[:3]))

    def ket_luan(self):
        dat = sum(1 for _, d in self.ds if d)
        print(f"Kết quả: {dat}/{len(self.ds)} mục đạt.")
        if dat == len(self.ds) and self.loi_ket:
            print(self.loi_ket)
        return 0 if dat == len(self.ds) else 1


def them(list_, title, due, viec):
    return {"list": list_, "title": title, "due": due, "them": viec}


def loi(list_, title, due, thong_bao):
    return {"list": list_, "title": title, "due": due, "loi": thong_bao}


VIEC_T4 = {"id": "T4", "title": "Chuẩn bị demo", "due": "2026-12-10", "done": False}
CA_HOP_LE = [
    them(T1_T3, "Chuẩn bị demo", "2026-12-10", VIEC_T4),
    them(T1_T3, "  Gọi khách hàng  ", None, {"id": "T4", "title": "Gọi khách hàng", "due": None, "done": False}),
    them([T1_T3[0], dict(T1_T3[1], id="T5")], "Họp khách", None,
         {"id": "T6", "title": "Họp khách", "due": None, "done": False}),
]
CA_TIEU_DE = [loi(T1_T3, "   ", "2026-12-10", LOI_TIEU_DE), loi(T1_T3, "", "abc", LOI_TIEU_DE)]
TIEU_DE_61 = "Gửi biên bản họp tổng kết tháng mười hai cho cả nhóm sản phẩm"  # 61 ký tự
CA_DO_DAI = [loi(T1_T3, TIEU_DE_61, "2026-12-10", LOI_DO_DAI)]
CA_HAN = [loi(T1_T3, "Nộp hồ sơ", "2026-12-32", LOI_HAN), loi(T1_T3, "Nộp hồ sơ", "10/12/2026", LOI_HAN)]

NHOM_HAM = [
    ("addTask thêm việc hợp lệ vào cuối với mã mới đúng quy tắc, trả về danh sách mới, danh sách gốc giữ nguyên", CA_HOP_LE),
    ("addTask báo lỗi khi tiêu đề rỗng (kiểm tiêu đề trước hạn)", CA_TIEU_DE),
    ("addTask báo lỗi khi tiêu đề quá 60 ký tự", CA_DO_DAI),
    ("addTask báo lỗi khi hạn không đúng quy định", CA_HAN),
]


def kiem_repo_co_ban(k, repo):
    """Các mục về git và test. Trả về True nếu repo là repo git."""
    code, top = git(repo, "rev-parse", "--show-toplevel")
    la_repo = code == 0 and Path(top.strip()).resolve() == Path(repo).resolve()
    if not k.muc("Thư mục là một repo git", la_repo,
                 f"Không thấy repo git ở {repo}. Kiểm đúng thư mục todo-app (có thư mục ẩn .git)."):
        return False
    _, log = git(repo, "log", "--format=%H %s")
    dong = [d.split(" ", 1) for d in log.strip().splitlines() if d.strip()]
    ma = [d[0] for d in dong]
    k.muc("Hai commit cũ còn nguyên, sau đó có đúng một commit mới",
          len(ma) == 3 and ma[1] == COMMIT_2 and ma[2] == COMMIT_1,
          "git log --oneline hiện tại:\n" + "\n".join(f"{d[0][:7]} {d[1] if len(d) > 1 else ''}" for d in dong) +
          f"\nMong đợi: một commit mới nằm trên {COMMIT_2[:7]}, rồi {COMMIT_1[:7]}; không sửa, không gộp commit cũ.")
    tin = nfc(dong[0][1].strip()) if dong and len(dong[0]) > 1 else ""
    k.muc(f"Commit mới nhất có thông điệp \"{THONG_DIEP}\"", len(ma) >= 3 and tin == nfc(THONG_DIEP),
          f"Thông điệp commit mới nhất: \"{tin}\"")
    _, st = git(repo, "status", "--short")
    k.muc("git status --short không in gì", st.strip() == "", "git status --short:\n" + st.rstrip())
    so, out = chay_test(repo)
    if so is None:
        k.muc(f"npm test: {SO_TEST} test, {SO_TEST} qua", False, out)
    else:
        k.muc(f"npm test: {SO_TEST} test, {SO_TEST} qua", so == {"tests": SO_TEST, "pass": SO_TEST, "fail": 0},
              f"npm test báo: tests {so['tests']}, pass {so['pass']}, fail {so['fail']}")
    return True


def main():
    for luong in (sys.stdout, sys.stderr):
        try:
            luong.reconfigure(encoding="utf-8")
        except Exception:
            pass
    for cong_cu in ("git", "node"):
        if not shutil.which(cong_cu):
            print(f"Không thấy {cong_cu} trong PATH. Cài {cong_cu} rồi chạy lại.")
            return 2
    repo = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent / "starter" / "todo-app"
    if not repo.is_dir():
        print(f"Không thấy thư mục {repo}.")
        return 2
    k = BaiKiem(f"Bài tổng hợp tại lớp Session 02 - kiểm repo {repo.name}")
    if kiem_repo_co_ban(k, repo):
        for ten, ca in NHOM_HAM:
            k.muc_ham(ten, chay_ham(repo, ca), ca)
    return k.ket_luan()


if __name__ == "__main__":
    sys.exit(main())
