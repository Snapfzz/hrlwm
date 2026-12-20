#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""mutation.py: run a committed mutation plan against a world (HRLWM historical eval).

Each mutation changes exactly one place, by an exact string replacement (the old string must occur exactly once), a
TSV edit, or a source-file digit flip. It runs on a private copy of the hrlwm repo (packages/formal/ and packs/) and of the
world and book directories (see world.py). Result classes per mutation (each runs on its own copy):
  diet-dinh-ly      Lean file changed; `lake build` red at a theorem or native_decide
  diet-bien-dich    Lean file changed; `lake build` red for another reason (syntax, types): still counted as killed
  diet-kiemtra      build green; `lake exe check` exits non-zero and prints "TỔNG:" or "[LỖI]"
  diet-kiemtra-chet build green; check exits non-zero without TỔNG/[LỖI] (crash): counted as killed
  khong-hop-le      timeout (900 s): outside the denominator
  song              build green and check exits 0
  khongBien         the old string is not found exactly once: not counted (the dry run catches it first: --kiem-kho)
  diet-van          (class G) default check exits 0 but a `check --van` pass differs from the baseline
  diet-dau-ra       (class G) default check exits 0 but its output differs from the baseline
Each result also gets a reason code and whether the kill is for the right reason (packages/python/hrlwm/bench/mutation.py,
reasons.tsv stage `mutation`):
  right reason   rejected_by_theorem (a theorem or native_decide example that states the property is false),
                 rejected_by_check (check exits non-zero with its report), output_changed (class G)
  wrong reason   compile_error (syntax, type or unknown-name error), check_crashed (exit non-zero, no report)
  void / none    mutant_timeout, mutant_survived
The kill rate that gates is the right-reason rate; the old rate (any kill) is printed beside it.
Class N is a control: neutral edits (`"expect": "pass"` in the plan) that must not change behaviour, such as a comment
or a blank line. One that breaks the build or the check is a failure of the harness or of a rule, zero are tolerated,
and the runner exits 1 if any occurs. Neutral edits never count as mutants.
Class G adds two `--van` passes (VAN_LUOT) on a chapter draft copied from the book's hoi-vi/01.md.

Plans. This runner does not generate mutations; it runs plans. A plan is a JSON file with a `ke_hoach` list. Entries
name files with `tep`:  `hrlwm:<path in the hrlwm repo>`  (`hrlwm:packages/formal/core/Hrlwm/Citation.lean`,
`hrlwm:packs/dai-viet-1516-1631/records/records.tsv`), a path relative to the world dir (`MortalWorld/Events.lean`,
`research/structure/canon.tsv`), or a book file (`hoi-vi/01.md`). Pass `--plan` once per plan; the plans are
concatenated. The pack ships its plan for the core and pack files; the world ships its own for book files. Entry ids
are unique across both.

Suspected equivalents: a surviving Lean mutation whose `lake exe export` JSON is identical to the baseline, or whose
check output is identical. This is a heuristic, NOT a proof of equivalence: a weakened rule that the current data
never touches also exports the same JSON. The report gives both rates (raw, and minus suspected).

Commands:
  python3 -I benchmarks/evals/historical/mutation.py --world PATH/TO/world --xuong DIR --ra DIR \
      --plan PACK_PLAN.json --plan WORLD_PLAN.json --kiem-kho        # dry run, no build
  python3 -I benchmarks/evals/historical/mutation.py --world ... --plan ... --plan ... --lop T --nhanh 1
  (--lop W,T limits classes; --nhanh sets parallel copies, at most 3; --sach clears .lake/build before each Lean mutation)
Run against committed trees: the runner reads and copies the working trees as they are, and records both HEADs.
"""
import collections
import json
import math
import os
import re
import shutil
import subprocess
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import argparse
import importlib.util
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "packages/python"))
from hrlwm.bench.mutation import classify, summarise  # noqa: E402
_sp = importlib.util.spec_from_file_location("world", os.path.join(os.path.dirname(os.path.abspath(__file__)), "world.py"))
wld = importlib.util.module_from_spec(_sp)
_sp.loader.exec_module(wld)
NOALIAS = {"files": {}, "prefixes": {}}


def vt(lay, rel: str) -> Path:
    """Path of `rel` (plan-style path, see the module doc) under a layout (live checkouts or a private copy)."""
    return Path(lay.candidates(rel, NOALIAS)[0])


LOP_TEN = collections.OrderedDict([
    ("D1", "Dữ liệu nhân vật (sinh, mất, khoảng sống, người thật)"),
    ("D2", "Dữ liệu sự kiện (năm, hồi, người có mặt, chết, giết, đánh, nguồn)"),
    ("D3", "Bằng chứng (nguồn, phát biểu, trích, niên hiệu, lịch)"),
    ("D4", "Mốc và chiếu (mốc sử, chiếu, lời chép)"),
    ("D5", "Khoảng trống (khoảng lịch, khoảng trống khai báo)"),
    ("D6", "Tri thức và đồ vật (biết, dùng biết, giữ và dùng vật)"),
    ("D7", "Địa lý, hành chính (địa danh, đơn vị, tên đọc)"),
    ("D8", "Chất liệu, từ cấm (chất liệu, từ sai thời)"),
    ("D9", "Nhân quả (huyết thống, quyết định)"),
    ("L", "Luật (toán tử, ngưỡng, nhánh điều kiện trong code luật)"),
    ("W", "Gỡ luật khỏi tatCaLoi (mỗi khoản một mutant)"),
    ("G", "Cổng Main (điều kiện, mã thoát, tổng)"),
    ("T", "Tầng thô và dữ liệu lúc chạy (ban-ghi, nguồn, văn hóa, bản thảo hồi)"),
    ("N", "Chỉnh sửa trung tính (kiểm chứng: không được đổi hành vi)"),
])
# Tổng 507. Lớp T gồm 4 nhóm con: tầng thô 20, nguồn 5, văn hóa 5, bản thảo hồi 5.
SACH = False  # --sach: clear .lake/build before each Lean mutation (slow; the default builds incrementally)
ENV = dict(os.environ, PATH=os.path.expanduser("~/.elan/bin") + os.pathsep + os.environ.get("PATH", ""))
Z = 1.959964


def wilson(k, n):
    if n == 0:
        return None, None, None
    p = k / n
    d = 1 + Z * Z / n
    c = (p + Z * Z / (2 * n)) / d
    h = Z * math.sqrt(p * (1 - p) / n + Z * Z / (4 * n * n)) / d
    return round(p, 4), round(max(0.0, c - h), 4), round(min(1.0, c + h), 4)




def ap_tsv(text, spec):
    dong = text.split("\n")
    i = spec["dong"]
    th = spec["thao"]
    if th == "xoa":
        del dong[i]
    elif th == "nhan":
        dong.insert(i, dong[i])
    elif th == "hoan":
        j = spec["voi"]
        dong[i], dong[j] = dong[j], dong[i]
    else:
        f = dong[i].split("\t")
        cot = dong[0].split("\t")
        idx = {c: k for k, c in enumerate(cot)}
        if th in ("nam+1", "nam-1"):
            k = idx["nam_tu"]
            if f[k].strip().lstrip("-").isdigit():
                f[k] = str(int(f[k]) + (1 if th == "nam+1" else -1))
            else:
                f[k] = "1"
        elif th == "kieu":
            k = idx["kieu_muc"]
            f[k] = "cm" if f[k] != "cm" else "tt"
        elif th == "sha1":
            k = idx["sha1"]
            s = f[k]
            if s:
                f[k] = ("0" if s[0] != "0" else "1") + s[1:]
        elif th == "van":
            k = idx["van"]
            f[k] = f[k] + "x"
        dong[i] = "\t".join(f)
    return "\n".join(dong)


def ap_tep(data: bytes, spec):
    if spec["thao"] == "lat-chu-so":
        ds = data.split(b"\n")
        i = spec["dong"] - 1
        if i < len(ds):
            ln = ds[i]
            for k, c in enumerate(ln):
                if 48 <= c <= 57:
                    ds[i] = ln[:k] + bytes([48 + (c - 48 + 1) % 10]) + ln[k + 1:]
                    break
        return b"\n".join(ds)
    if spec["thao"] == "xoa":
        ds = data.decode("utf-8").split("\n")
        del ds[spec["dong"]]
        return "\n".join(ds).encode("utf-8")
    if spec["thao"] == "cot+1":
        ds = data.decode("utf-8").split("\n")
        i, c = spec["dong"], spec["cot"]
        f = ds[i].split("\t")
        if c < len(f) and f[c].strip().lstrip("-").isdigit():
            f[c] = str(int(f[c]) + 1)
        ds[i] = "\t".join(f)
        return "\n".join(ds).encode("utf-8")
    if spec["thao"] == "thay-o":
        ds = data.decode("utf-8").split("\n")
        f = ds[spec["dong"]].split("\t")
        f[spec["cot"]] = spec["moi"]
        ds[spec["dong"]] = "\t".join(f)
        return "\n".join(ds).encode("utf-8")
    if spec["thao"] == "chen":
        s = data.decode("utf-8")
        cho = s.find("\n\n")
        cho = cho + 2 if cho >= 0 else 0
        s = s[:cho] + f"Người ấy nhắc tới {spec['chu']} giữa đường.\n\n" + s[cho:]
        return s.encode("utf-8")
    return data


# ---------------------------------------------------------------- lớp mới (vòng 9): mô-đun chưa có đột biến

# Mô-đun vòng 8–9 chưa có đột biến (EVAL-08 mục 3, lỗ 8). Mỗi lớp: đột biến code Lean (một chỗ, chuỗi nguyên văn

LOP_MOI = collections.OrderedDict([
    ("NN", "Ngôn ngữ (NgonNgu: một âm tiết, nhánh lỗi, nguồn rỗng)"),
    ("TT", "Thực tại (ThucTai: ngân sách Foucault, nhung lỗi, kiểu canon)"),
    ("VH", "Văn hóa (VanHoa: quét lệch thời, trùng tuSaiThoi, số âm)"),
    ("TR", "Tầng thô (TangTho: luật từng dòng bản ghi)"),
    ("DC", "Đối chiếu (DoiChieu: câu trích, năm khai, can chi)"),
    ("TN", "Tên người (TenNguoi: đồng danh, ngoại lệ, tước, tsv)"),
    ("DL", "Địa lý bảng (DiaLyBang: vị trí theo cảnh, địa điểm, tsv)"),
    ("LP", "Lịch tháng (LichPhap: niên hiệu, tháng nhuận, tsv)"),
    ("CN", "Canon (Canon: liên kết, khớp năm, bắt buộc, tsv)"),
    ("GG", "Gieo–gặt (GieoGat: ngưỡng, hồi dẫn ý, tsv)"),
    ("MT", "Mô-típ (Motif: trích dẫn, đếm, tsv)"),
])
LOP_TEN.update(LOP_MOI)



def sh(cmd, cwd, timeout=900):
    p = subprocess.run(cmd, cwd=cwd, env=ENV, capture_output=True, text=True, timeout=timeout)
    return p.returncode, p.stdout, p.stderr


def ghi(p: Path, data):
    p.parent.mkdir(parents=True, exist_ok=True)
    if isinstance(data, bytes):
        p.write_bytes(data)
    else:
        p.write_text(data, encoding="utf-8", newline="")


def chay_mot(dst: Path, m, goc_bytes, base, lock, log):
    rec = {"id": m["id"], "lop": m["lop"], "nhom": m.get("nhom", ""), "tep": m["tep"], "dong": m["dong"],
           "mo_ta": m["mo_ta"], "khoa": m["khoa"], "kieu": m["kieu"], "trang_thai": "", "ghi_chu": "", "xuat_giong": None,
           "kiemtra_giong": None, "giay": 0.0, "ky_vong": m.get("expect", "reject"), "ly_do": "", "dung_ly_do": None}
    outcome = {}
    t0 = time.time()
    phuc_hoi = []
    tmp = None
    try:
        dich = vt(dst, m["tep"])
        extra = []
        build = False
        if m["kieu"] == "chuoi":
            raw = goc_bytes[m["tep"]].decode("utf-8")
            if raw.count(m["cu"]) != 1:
                rec["trang_thai"] = "khongBien"
                rec["ghi_chu"] = f"chuỗi cũ có {raw.count(m['cu'])} lần"
                return rec
            ghi(dich, raw.replace(m["cu"], m["moi"], 1))
            phuc_hoi.append((dich, m["tep"]))
            build = m["tep"].endswith(".lean")
        elif m["kieu"] == "tsv":
            tmp = Path(dst.hr).parent / "tmp" / f"{m['id']}.tsv"
            ghi(tmp, ap_tsv(goc_bytes[m["tep"]].decode("utf-8"), m["spec"]))
            extra = ["--ban-ghi", str(tmp)]
        elif m["kieu"] == "tep":
            ghi(dich, ap_tep(goc_bytes[m["tep"]], m["spec"]))
            phuc_hoi.append((dich, m["tep"]))
        if build:
            if SACH:
                shutil.rmtree(Path(dst.world) / ".lake" / "build", ignore_errors=True)
            rc, out, err = sh(["lake", "build"], Path(dst.world))
            if rc != 0:
                # Build đỏ là đã giết, kể cả lỗi cú pháp/kiểu (yêu cầu bản chuẩn). Tách nhãn để báo cáo.
                ghi_out = out + err
                outcome = {"build_ok": False, "build_output": ghi_out}
                rec["ghi_chu"] = next((l for l in ghi_out.splitlines() if "error" in l.lower()), "")[:200]
                rec["trang_thai"] = ("diet-dinh-ly" if re.search(r"native_decide|theorem|decide", ghi_out)
                                     else "diet-bien-dich")
                return rec
        rc, out, err = sh(["lake", "exe", "check", *extra], Path(dst.world))
        kq = out + err
        outcome = {"build_ok": True if build else None, "check_rc": rc, "check_output": out}
        if rc != 0:
            if "TỔNG:" in out or "[LỖI]" in out:
                rec["trang_thai"] = "diet-kiemtra"
                rec["ghi_chu"] = next((l.strip() for l in out.splitlines() if "[LỖI]" in l or "TỔNG" in l), "")[:200]
            else:
                # kiemtra thoát khác 0 mà không in TỔNG/[LỖI] (chết, panic): vẫn là đã giết, nhãn riêng
                rec["trang_thai"] = "diet-kiemtra-chet"
                rec["ghi_chu"] = (err or out).strip().splitlines()[-1][:200] if (err or out).strip() else "kiemtra chết"
            return rec
        if m["lop"] == "G" and "van" in base:
            # Lớp G: đột biến diệt nếu bất kỳ lượt nào lệch đầu ra hoặc mã thoát so với gốc
            rec["kiemtra_giong"] = (out == base["kiemtra_out"])
            outcome["output_same"] = rec["kiemtra_giong"]
            if not rec["kiemtra_giong"]:
                rec["trang_thai"] = "diet-dau-ra"
                rec["ghi_chu"] = "kiemtra mặc định thoát 0 nhưng đầu ra khác gốc"
                return rec
            for ten, (rc_g, out_g) in base["van"].items():
                rc_v, out_v, _ = sh(["lake", "exe", "check", *van_args(ten, base["draft"])], Path(dst.world))
                if rc_v != rc_g or out_v != out_g:
                    outcome["output_same"] = False
                    rec["trang_thai"] = "diet-van"
                    rec["ghi_chu"] = (f"{ten}: thoát {rc_v} (gốc {rc_g}), "
                                      f"đầu ra {'khác' if out_v != out_g else 'giống'} gốc")[:200]
                    return rec
        rec["trang_thai"] = "song"
        if build:
            # tương đương nghi ngờ chỉ xét cho đột biến tệp Lean: xuat JSON giống hệt gốc
            rc2, out2, _ = sh(["lake", "exe", "export"], Path(dst.world))
            rec["xuat_giong"] = (rc2 == 0 and out2 == base["xuat_out"])
        return rec
    except subprocess.TimeoutExpired:
        rec["trang_thai"] = "khong-hop-le"
        rec["ghi_chu"] = "quá thời gian"
        outcome = {"timed_out": True}
        return rec
    finally:
        if outcome or rec["trang_thai"]:
            rec["ly_do"], rec["dung_ly_do"] = classify(outcome, rec["ky_vong"]) if rec["trang_thai"] != "khongBien" else ("", None)
        for p, rel in phuc_hoi:
            ghi(p, goc_bytes[rel])
        if tmp and tmp.exists():
            tmp.unlink()
        rec["giay"] = round(time.time() - t0, 1)
        with lock:
            with open(log, "a", encoding="utf-8") as f:
                f.write(json.dumps(rec, ensure_ascii=False) + "\n")



def tao_ban_sao(live, dst: Path):
    """Private copy: dst/hrlwm (formal, packs), dst/book (hoi-vi, book files, world); returns its Layout.
    A world with no book is copied into dst/hrlwm at its repository-relative place and has no book directory."""
    rc = subprocess.run([sys.executable, "-I", os.path.join(live.hr, "packages/tools", "historical", "pack.py"), "verify",
                         "--pack", wld.PACK], cwd=live.hr).returncode
    if rc != 0:
        raise SystemExit("[STOP] pack data does not match pack.lock.json (run packages/tools/historical/pack.py fetch)")
    if dst.exists():
        shutil.rmtree(dst)
    hr = dst / "hrlwm"
    for d in ("packages/formal", "packs"):
        shutil.copytree(os.path.join(live.hr, d), hr / d, symlinks=True, ignore=shutil.ignore_patterns(".cache"))
    if live.book is None:
        # A world with no book (pack-world) lives inside the repository, and `check` finds the pack data by that
        # position: copy it to the same place inside the repository copy and point its requires there.
        wd = hr / os.path.relpath(live.world, live.hr)
        shutil.copytree(live.world, wd, symlinks=True)
        wld.use_local_requires(str(wd), str(hr))
        return wld.Layout(str(wd), None, str(hr))
    bk = dst / "book"
    bk.mkdir(parents=True)
    # the world sits inside the book dir; keep its place relative to the book dir
    wrel = os.path.relpath(live.world, live.book)
    shutil.copytree(live.world, bk / wrel, symlinks=True, ignore=shutil.ignore_patterns(".hrlwm"))
    os.symlink(str(hr), str(bk / wrel / ".hrlwm"))
    wld.use_local_requires(str(bk / wrel), str(hr))
    shutil.copytree(os.path.join(live.book, "hoi-vi"), bk / "hoi-vi", symlinks=False)
    for f in wld.BOOK_FILES:
        if os.path.isfile(os.path.join(live.book, f)):
            shutil.copy2(os.path.join(live.book, f), bk / f)
    return wld.Layout(str(bk / wrel), str(bk), str(hr))


def ap_duoc(m, nguon: Path, cache):
    """Kiểm khô: áp đột biến lên bản gốc trong bộ nhớ (không build). Trả None nếu áp được đúng một lần,
    hoặc lý do nếu không. Chuỗi: đúng một lần và khác chuỗi mới. tsv/tep: kết quả phải khác gốc
    (thao tác không đổi gì thì coi là không áp được, vì kiemtra sẽ chạy trên bản gốc và báo 'sống' giả)."""
    rel = m["tep"]
    if rel not in cache:
        cache[rel] = vt(nguon, rel).read_bytes()
    goc = cache[rel]
    try:
        if m["kieu"] == "chuoi":
            n = goc.decode("utf-8").count(m["cu"])
            if n != 1:
                return f"chuỗi cũ có {n} lần"
            return None if m["cu"] != m["moi"] else "chuỗi mới trùng chuỗi cũ"
        if m["kieu"] == "tsv":
            txt = goc.decode("utf-8")
            return None if ap_tsv(txt, m["spec"]) != txt else "tsv: thao tác không đổi tệp"
        if m["kieu"] == "tep":
            return None if ap_tep(goc, m["spec"]) != goc else "tep: thao tác không đổi tệp"
    except (IndexError, KeyError, ValueError) as e:
        return f"lỗi khi áp: {type(e).__name__}"
    return f"kiểu lạ {m['kieu']}"




# Lượt `kiemtra --van` bổ sung cho lớp G: đường chayVan (Main.lean) mà kiemtra mặc định không chạy.
# {draft} là một hồi có sẵn trong hoi-vi/ được sao ra thư mục nháp (chỉ đọc nguồn).
VAN_LUOT = [("van-hoi1", ["--van", "{draft}", "--hoi", "1"]),
            ("van-mac-dinh", ["--van", "{draft}"])]


def van_args(nhan, draft):
    for ten, args in VAN_LUOT:
        if ten == nhan:
            return [a.replace("{draft}", str(draft)) for a in args]
    raise KeyError(nhan)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--world", default="", help="world directory (book-side Lean package with book.json); or env HRLWM_WORLD")
    ap.add_argument("--xuong", required=True, help="scratch directory for the working copies")
    ap.add_argument("--ra", required=True, help="result directory (JSON, MD)")
    ap.add_argument("--seed", type=int, default=1, help="recorded in the report only (plans are fixed)")
    ap.add_argument("--nhanh", type=int, default=3, help="parallel copies (at most 3)")
    ap.add_argument("--lop", default="", help="only these classes, for example D1,L,T")
    ap.add_argument("--sach", action="store_true", help="clear .lake/build before each Lean mutation (slow)")
    ap.add_argument("--plan", action="append", required=True, help="plan JSON; repeat for several plans")
    ap.add_argument("--kiem-kho", action="store_true", help="dry run: apply each mutation in memory, no build")
    a = ap.parse_args()
    global SACH
    SACH = a.sach
    world = wld.world_dir()
    live = wld.Layout(world, wld.book_dir(world), wld.hrlwm_repo(world))
    xuong = Path(a.xuong).resolve()
    ra = Path(a.ra).resolve()
    ra.mkdir(parents=True, exist_ok=True)
    nhanh = max(1, min(3, a.nhanh))
    chon_lop = [x.strip() for x in a.lop.split(",") if x.strip()] or list(LOP_TEN)

    plan_day_du = []
    ke_hoach = {"seed": a.seed, "ghi_chu": "concatenation of: " + ", ".join(os.path.basename(p) for p in a.plan)}
    for p in a.plan:
        doc_kh = json.loads(Path(p).read_text(encoding="utf-8"))
        plan_day_du += doc_kh["ke_hoach"]
        ke_hoach.update({k: v for k, v in doc_kh.items() if k not in ("so_luong", "ke_hoach", "da_thay")})
    ids = [m["id"] for m in plan_day_du]
    if len(ids) != len(set(ids)):
        raise SystemExit("[STOP] duplicate ids across plans")
    ke_hoach.update({"so_luong": len(plan_day_du), "ke_hoach": plan_day_du})
    plan = [m for m in plan_day_du if m["lop"] in chon_lop]
    (ra / "plan.json").write_text(json.dumps(ke_hoach, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"Plans: {len(plan_day_du)} entries; selected {len(plan)}", file=sys.stderr)
    if a.kiem_kho:
        cache = {}
        khong = [(m, ly) for m in plan if (ly := ap_duoc(m, live, cache))]
        print(f"Dry run: {len(plan)} entries, {len(khong)} not applicable", file=sys.stderr)
        for m, ly in khong:
            print(f"  {m['id']} {m['kieu']} {m['tep']} [{m['mo_ta']}]: {ly}", file=sys.stderr)
        sys.exit(1 if khong else 0)

    # ---- baseline: copies, original, baseline
    goc_bytes = {}
    for m in plan:
        goc_bytes.setdefault(m["tep"], vt(live, m["tep"]).read_bytes())
    dsts = [tao_ban_sao(live, xuong / f"w{i}") for i in range(nhanh)]
    dsts_world = [Path(d.world) for d in dsts]
    for d in dsts_world:
        shutil.rmtree(d / ".lake" / "build", ignore_errors=True)
    rc, base_out, base_err = sh(["lake", "build"], dsts_world[0])
    rc_b2, _, _ = sh(["lake", "build", "export"], dsts_world[0])
    rc_k, kiem_out, _ = sh(["lake", "exe", "check"], dsts_world[0])
    rc_x, xuat_out, _ = sh(["lake", "exe", "export"], dsts_world[0])
    if rc_k != 0:
        print("ERROR: the unmodified check is not clean; stopping", file=sys.stderr)
        sys.exit(2)
    phien_ban = json.loads(xuat_out)["phienBan"]
    base = {"kiemtra_out": kiem_out, "xuat_out": xuat_out}
    if any(m["lop"] == "G" for m in plan):
        draft = xuong / "van-nhap.md"
        shutil.copyfile(vt(live, "hoi-vi/01.md"), draft)
        base["draft"] = draft
        base["van"] = {}
        for ten, _ in VAN_LUOT:
            rc_v, out_v, _ = sh(["lake", "exe", "check", *van_args(ten, draft)], dsts_world[0])
            base["van"][ten] = (rc_v, out_v)
        print("Baseline --van: " + ", ".join(f"{t} exit {r}" for t, (r, _) in base["van"].items()), file=sys.stderr)
    (ra / "co-so.txt").write_text(f"phienBan={phien_ban}\nkiemtra rc=0\n{kiem_out}", encoding="utf-8")
    print(f"Baseline: {phien_ban}, check exit 0", file=sys.stderr)

    log = xuong / "tien-do.jsonl"
    xong = set()
    if log.exists():
        for line in log.read_text(encoding="utf-8").splitlines():
            if line.strip():
                xong.add(json.loads(line)["id"])
    con = [m for m in plan if m["id"] not in xong]
    lock = threading.Lock()
    nhom = [con[i::nhanh] for i in range(nhanh)]
    t0 = time.time()

    def lam(i):
        for m in nhom[i]:
            chay_mot(dsts[i], m, goc_bytes, base, lock, log)

    with ThreadPoolExecutor(max_workers=nhanh) as ex:
        list(ex.map(lam, range(nhanh)))
    print(f"Done in {round(time.time() - t0)} s", file=sys.stderr)

    ket = [json.loads(l) for l in log.read_text(encoding="utf-8").splitlines() if l.strip()]
    ket_map = {r["id"]: r for r in ket}
    viet_xong = [ket_map[m["id"]] for m in plan if m["id"] in ket_map]
    tong_hop(ra, viet_xong, phien_ban, a, live)


def ly_do_summary(recs, neutral):
    """Counts by reason code and the right-reason kill rate (see packages/python/hrlwm/bench/mutation.py)."""
    by_code = collections.Counter(r["ly_do"] for r in recs + neutral if r.get("ly_do"))
    rows = [(r["ly_do"], r["dung_ly_do"], r["ky_vong"]) for r in recs + neutral if r.get("ly_do")]
    out = summarise(rows)
    n = out["right"] + out["wrong"] + out["survived"]
    out["kill_rate_right"] = wilson(out["right"], n)
    out["kill_rate_any_kill"] = wilson(out["right"] + out["wrong"], n)
    out["theo_ly_do"] = dict(sorted(by_code.items()))
    return out


def tong_hop(ra, recs, phien_ban, a, nguon):
    neutral = [r for r in recs if r.get("ky_vong") == "pass"]
    recs = [r for r in recs if r.get("ky_vong") != "pass"]
    ly = ly_do_summary(recs, neutral)
    lop_rows = []
    tong = collections.Counter()

    def thong_ke(rs):
        c = collections.Counter(r["trang_thai"] for r in rs)
        dau = len(rs) - c["khongBien"]
        song = [r for r in rs if r["trang_thai"] == "song"]
        tuong_duong = [r for r in song if r.get("xuat_giong") is True]
        diet = (c["diet-kiemtra"] + c["diet-dinh-ly"] + c["diet-bien-dich"] + c["diet-kiemtra-chet"]
                + c["diet-van"] + c["diet-dau-ra"])
        hop_le = diet + len(song)
        eq = len(tuong_duong)
        raw_p, raw_lo, raw_hi = wilson(diet, hop_le)
        ex_p, ex_lo, ex_hi = wilson(diet, hop_le - eq)
        return {"ap_dung": dau, "khong_bien": c["khongBien"], "diet": diet,
                "diet_kiemtra": c["diet-kiemtra"], "diet_dinh_ly": c["diet-dinh-ly"],
                "diet_bien_dich": c["diet-bien-dich"], "diet_kiemtra_chet": c["diet-kiemtra-chet"],
                "diet_van": c["diet-van"], "diet_dau_ra": c["diet-dau-ra"],
                "song": len(song), "khong_hop_le": c["khong-hop-le"], "tuong_duong_nghi_ngo": eq,
                "ti_le_tho": raw_p, "wilson_tho": [raw_lo, raw_hi], "mau_so_tho": hop_le,
                "ti_le_tru_tuong_duong": ex_p, "wilson_tru_tuong_duong": [ex_lo, ex_hi],
                "mau_so_tru_tuong_duong": hop_le - eq}

    for lop, ten in LOP_TEN.items():
        rs = [r for r in recs if r["lop"] == lop]
        if not rs:
            continue
        s = thong_ke(rs)
        lop_rows.append((lop, ten, s))
    tong_s = thong_ke(recs)
    nhom_nh = sorted({r["nhom"] for r in recs if r.get("nhom")})
    nhom_s = thong_ke([r for r in recs if r.get("nhom")]) if nhom_nh else None
    doc = {"phienBan": phien_ban, "seed": a.seed, "sha_nguon": git_sha(nguon),
           "so_dot_bien_ke_hoach": len(recs), "tong": tong_s,
           "lop": {lop: dict(ten=ten, **s) for lop, ten, s in lop_rows}, "theo_ly_do": ly, "chi_tiet": recs + neutral}
    if nhom_nh:
        doc["nhom_bo_sung"] = {"nhom": nhom_nh, **nhom_s}
    (ra / f"{phien_ban}.json").write_text(json.dumps(doc, ensure_ascii=False, indent=1), encoding="utf-8")

    def pct(x):
        return "—" if x is None else f"{x * 100:.1f}%"

    L = []
    L.append(f"# Đột biến dot-bien: {phien_ban}\n")
    L.append(f"Seed {a.seed}; SHA nguồn `{git_sha(nguon)}`; {len(recs)} đột biến trong kế hoạch.")
    L.append("Diệt = mọi trường hợp build đỏ (định lý, native_decide, cú pháp, kiểu), hoặc kiemtra thoát khác 0 "
             "(có TỔNG/[LỖI], hoặc chết). Hết giờ và khongBien không vào mẫu số.")
    L.append("Tương đương nghi ngờ: đột biến tệp Lean sống có xuat JSON giống hệt gốc. "
             "Đây là heuristic, không chứng minh tương đương; luật yếu nhưng dữ liệu không chạm tới cũng cho xuat giống hệt.\n")
    L.append("| Lớp | Mô tả | Áp dụng | Diệt | Sống | Hết giờ | Tương đương nghi ngờ | Tỉ lệ diệt thô (Wilson 95%) | Trừ tương đương nghi ngờ (Wilson 95%) |")
    L.append("|---|---|---:|---:|---:|---:|---:|---|---|")

    def dong(lop, ten, s):
        return (f"| {lop} | {ten} | {s['ap_dung']} | {s['diet']} | {s['song']} | {s['khong_hop_le']} | "
                f"{s['tuong_duong_nghi_ngo']} | {pct(s['ti_le_tho'])} [{pct(s['wilson_tho'][0])}, {pct(s['wilson_tho'][1])}] "
                f"| {pct(s['ti_le_tru_tuong_duong'])} [{pct(s['wilson_tru_tuong_duong'][0])}, {pct(s['wilson_tru_tuong_duong'][1])}] |")
    for lop, ten, s in lop_rows:
        L.append(dong(lop, ten, s))
    L.append(dong("Tổng", "tất cả lớp", tong_s))
    if nhom_nh:
        L.append(dong(f"(trong D2) {nhom_nh[0]}", "đột biến nhắm hồi, đã tính vào lớp D2", nhom_s))
    L.append("")
    L.append(f"Khongbien (chuỗi cũ không duy nhất, không tính): {tong_s['khong_bien']}. "
             f"Mẫu số thô {tong_s['mau_so_tho']}, trừ tương đương nghi ngờ {tong_s['mau_so_tru_tuong_duong']}.\n")
    L.append("## Reasons (kills by the right reason)\n")
    L.append("A kill is for the right reason when a theorem, a native_decide example or the check's own report rejects the "
             "mutant; a build that fails on syntax, types or unknown names, or a check that crashes, is a wrong-reason kill "
             "and does not count toward the gate. Survivors and timeouts are not kills.\n")
    L.append("| Reason code | Count |")
    L.append("|---|---:|")
    for code, n in ly["theo_ly_do"].items():
        L.append(f"| {code} | {n} |")
    L.append("")
    rr, rr_lo, rr_hi = ly["kill_rate_right"]
    aa, aa_lo, aa_hi = ly["kill_rate_any_kill"]
    L.append(f"Right-reason kills {ly['right']}, wrong-reason kills {ly['wrong']}, survivors {ly['survived']}, "
             f"timeouts {ly['void']}. Right-reason kill rate {pct(rr)} [{pct(rr_lo)}, {pct(rr_hi)}]; "
             f"any kill {pct(aa)} [{pct(aa_lo)}, {pct(aa_hi)}] (the old definition).\n")
    L.append("## Neutral edits (control, zero tolerated)\n")
    failed = ", ".join(r["id"] for r in neutral if r["ly_do"] == "neutral_edit_rejected")
    L.append(f"{ly['neutral_total'] - ly['neutral_failed']} of {ly['neutral_total']} neutral edits left the build and the "
             f"check green." + ("" if ly["neutral_ok"] else " FAILED: " + failed) + "\n")
    L.append("## Đột biến sống (lỗ hổng cần xử lý)\n")
    L.append("| Mã | Lớp | Tệp:dòng | Thay đổi | Xuat giống | Đầu ra kiemtra giống | Ghi chú |")
    L.append("|---|---|---|---|---|---|---|")
    for r in recs:
        if r["trang_thai"] != "song":
            continue
        L.append(f"| {r['id']} | {r['lop']} | {r['tep']}:{r['dong']} | {r['mo_ta']} | "
                 f"{'có' if r.get('xuat_giong') else ('không' if r.get('xuat_giong') is False else 'n/a')} | "
                 f"{'có' if r.get('kiemtra_giong') else 'không'} | {r.get('ghi_chu', '')} |")
    L.append("")
    L.append("## Hết giờ (không tính)\n")
    for r in recs:
        if r["trang_thai"] == "khong-hop-le":
            L.append(f"- {r['id']} {r['mo_ta']}: {r['ghi_chu']}")
    L.append("")
    (ra / f"{phien_ban}.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print(f"Ghi {ra}/{phien_ban}.json và .md", file=sys.stderr)
    print(f"Right-reason kills {ly['right']}, wrong-reason {ly['wrong']}, survivors {ly['survived']}; "
          f"neutral edits {ly['neutral_total'] - ly['neutral_failed']}/{ly['neutral_total']} passed", file=sys.stderr)
    if not ly["neutral_ok"]:
        print("CONTROL FAILED: a neutral edit changed behaviour", file=sys.stderr)
        sys.exit(1)


def git_sha(lay):
    """Short HEADs of the book repo and the hrlwm repo behind a layout."""
    out = []
    for nhan, p in (("book", lay.world), ("hrlwm", lay.hr)):
        try:
            r = subprocess.run(["git", "-C", str(p), "rev-parse", "--short", "HEAD"], capture_output=True, text=True)
            out.append(f"{nhan}@{r.stdout.strip() or '?'}")
        except OSError:
            out.append(f"{nhan}@?")
    return "+".join(out)


if __name__ == "__main__":
    main()
