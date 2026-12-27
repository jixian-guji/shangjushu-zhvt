# -*- coding: utf-8 -*-
r"""子书五部批量排版（2026-12-28）：商君書 / 公孙龙子 / 道德經 / 潜夫论 / 慎子。

统一口径（战国策定稿）：
  · 主干 zhvt-5ju-2lie：每段只写一行 \hspace*{2em}…\\，末段 \par；
  · 宫墙红 #9A2E2E 版框 + class 原生 title 框钤印 + 书口 18pt/16pt \hfil 居中；
  · 现代标点 → 圆圈句读；简→繁（opencc s2t，仅简体书）；
  · 单卷本（最大潜夫论 4.6 万字 ≈ 120 页，不分册）；
  · 总目走 mulu.toc 预生成 + \RenewDocumentCommand\tableofcontents。
"""
import pathlib
import re
import shutil
import subprocess
import sys

import opencc

BASE = pathlib.Path(__file__).resolve().parent
SRC_ROOT = pathlib.Path("C:/git/core-books/子书")
SEAL = pathlib.Path("C:/Users/Administrator/Desktop/LaTex/github_upload/zhanguoce-zhvt/模板/yshs.png")
FONT_PATH = "C:/Users/Administrator/Desktop/LaTex/fonts/"
MAIN_FONT_PATH = "C:/Users/Administrator/texmf/fonts/opentype/public/GenRyuMin2TW/"

PREAMBLE = r"""\documentclass{zhvt-classic}
\usepackage{xcolor}
\usepackage{graphicx}
\definecolor{gongqianghong}{HTML}{9A2E2E}
\ExplSyntaxOn
\color_set:nnn { gongqianghong } { HTML } { 9A2E2E }
\ExplSyntaxOff
\zhvtset{
  grid color       = gongqianghong,
  main font        = GenRyuMin2TW-SB,
  main font path   = @MAIN_FONTPATH@,
  jiazhu font      = GenRyuMin2TW-M,
  jiazhu font path = @MAIN_FONTPATH@,
  shukou page number chars = 5,
  shukou title chars = 4,
}

\newCJKfontfamily{\qijifont}[Path=@FONTPATH@, Extension=.ttf, RawFeature={vertical:+vert:+vhal}]{qiji-combo}

\title{@BOOK@}[@DISPLAY@][2.2]
\author{@AUTHOR@}
\maker{闲叟漫记·重製}

\ExplSyntaxOn
\AtBeginDocument{
  \dim_set:Nn \l__zhvt_shukou_chapter_title_start_dim
    { \l__zhvt_shukou_title_height_dim + \l__zhvt_font_size_dim * 2 }
  \dim_set:Nn \l__zhvt_shukou_page_number_start_dim
    { \l__zhvt_shukou_chapter_title_start_dim + \l__zhvt_shukou_chapter_title_height_dim }
}
\NewDocumentCommand { \smartclear } { } {
  \int_compare:nNnTF { \value{thisframe} } = { 2 }
    { \newpage\newpage }
    { \clearpage }
}
\NewDocumentCommand { \juan } { mm } {
  \smartclear
  \tl_set:Nn \l__zhvt_chapter_title_tl { #1 }
  \tl_set:Nn \l_tmpa_tl { #2 }
  \addtocontents { toc } { \par \hspace { 2em } \fontsize{27.2pt}{14.4mm}\selectfont #1 }
  \skip_horizontal:n { \l__zhvt_font_size_dim * 4 }
  \l_tmpa_tl
  \par
  \thispagestyle { empty }
}
\NewDocumentCommand { \pian } { mm } {
  \par
  \tl_set:Nn \l__zhvt_chapter_title_tl { #1 }   % 书口章题同步
  \skip_horizontal:n { \l__zhvt_font_size_dim * 2 }
  { \color{gongqianghong}\fontsize{21pt}{27.2pt}\selectfont #1 }
  \par
  \tl_set:Nn \l_tmpc_tl { #1 }
  \int_step_inline:nn { 14 - \str_count:n { #1 } }
    { \tl_put_right:Nn \l_tmpc_tl { 　 } }
  \tl_set:Nx \l_tmpb_tl { \zhnum { page } }
  \tl_put_left:Nn \l_tmpb_tl { \hspace { 1em } }
  \tl_put_left:Nn \l_tmpb_tl { \l_tmpc_tl }
  \tl_put_left:Nn \l_tmpb_tl { \par \hspace { 0.5em } \fontsize{27.2pt}{14.4mm}\selectfont #2 }
  \addtocontents { toc } { \l_tmpb_tl }
}
\ExplSyntaxOff

\begin{document}
\xeCJKDeclareCharClass{CJK}{"25A1}

\ExplSyntaxOn
\cs_set_protected:Npn \__zhvt_set_shukou_content: {
  \setstaticcontents * { title } {
    \vbox_to_ht:nn { \l__zhvt_baseline_skip_dim } {
      \vskip 14.2pt
      \hbox_to_wd:nn { \l__zhvt_shukou_title_height_dim } {
        \hfil
        \rotatebox [ origin = c ] { 90 } {
          \includegraphics [ width = 7mm , height = 33.8mm ] { yshs.png }
        }
        \hfil
      }
    }
  }
  \setdynamiccontents * { chapter }
  { \color{gongqianghong} \vbox { \vskip 8.2pt \hbox to \l__zhvt_shukou_chapter_title_height_dim
      { \hfil \fontsize{18pt}{18pt}\selectfont \l__zhvt_title_str \quad \l__zhvt_chapter_title_tl \hfil } } }
  \setdynamiccontents * { page~number }
  { \color{gongqianghong} \vbox { \vskip 9.2pt \hbox to \l__zhvt_shukou_page_number_height_dim
      { \hfil \fontsize{16pt}{16pt}\selectfont \zhnum { page } \hfil } } }
}
\__zhvt_set_shukou_content:
\ExplSyntaxOff

\maketitle
\tableofcontents
"""

TOC_PREAMBLE_EXTRA = r"""
\RenewDocumentCommand \tableofcontents { } {
  \clearpage
  目錄
  \input{mulu.toc}
  \clearpage
}
"""

PIAN_RE = re.compile(r"^[^，。：；\s]{1,12}第[一二三四五六七八九十百零〇]+$")
CC = opencc.OpenCC("s2t")


def to_fan(s):
    return CC.convert(s)


def to_judu(s):
    for ch in "“”‘’《》（）()…—〔〕":
        s = s.replace(ch, "")
    s = s.replace("：", "。").replace("！", "。").replace("？", "。")
    s = s.replace("；", "、").replace("，", "、")
    s = s.replace(":", "。").replace("!", "。").replace("?", "。")
    s = s.replace(",", "、").replace(".", "。")
    s = s.replace("─", "。")            # 商君書 7 處「──」破折號
    s = re.sub(r"[\ue000-\uf8ff]", "□", s)   # PUA 造字残留（潛夫論 U+E413）
    return s


def han_count(s):
    return sum(1 for c in s if "\u4e00" <= c <= "\u9fff")


def strip_no(title):
    return re.sub(r"第[一二三四五六七八九十百零〇]+$", "", title).strip()


def parse_shangjun():
    """商君書：26 篇，篇题「更法第一」列首，正文段以空行分隔。繁体直用。"""
    lines = (SRC_ROOT / "商君書.txt").read_text(encoding="utf-8").splitlines()
    pians, cur = [], None
    for l in lines:
        t = l.strip()
        if not t:
            continue
        if PIAN_RE.match(t):
            cur = {"title": strip_no(t), "paras": []}
            pians.append(cur)
        elif cur is not None:
            cur["paras"].append(to_judu(t))
    return pians


def parse_gongzilongzi():
    """公孙龙子：6 篇，简体。篇题出现两遍（目录+正文），目录块篇题后紧跟篇题则跳过。"""
    lines = (SRC_ROOT / "公孙龙子-战国-公孙龙.txt").read_text(encoding="utf-8").splitlines()
    pians, cur = [], None
    for l in lines:
        t = l.strip()
        if not t or t.startswith("《公孙龙子》"):
            continue
        if PIAN_RE.match(t):
            if cur is not None and not cur["paras"]:
                continue  # 目录块（无正文紧跟）
            cur = {"title": to_fan(strip_no(t)), "paras": []}
            pians.append(cur)
        elif cur is not None:
            cur["paras"].append(to_judu(to_fan(t)))
    return pians


def parse_daodejing():
    """道德經：81 章，繁体。章题「○ 第N章」，正文段以空行分隔。"""
    lines = (SRC_ROOT / "道德經.txt").read_text(encoding="utf-8").splitlines()
    chapters, cur = [], None
    for l in lines:
        t = l.strip()
        if not t or t == "道德經" or t == "老子":
            continue
        m = re.match(r"^○\s*第([一二三四五六七八九十百零〇]+)章$", t)
        if m:
            cur = {"title": "第%s章" % m.group(1), "paras": []}
            chapters.append(cur)
        elif cur is not None:
            cur["paras"].append(to_judu(t))
    return chapters


def parse_qianfuzhuan():
    """潜夫论：10 卷 36 篇，简体。卷题列首「卷N」，篇题缩进「　　赞学第一」。卷首《四库提要》跳过。"""
    lines = (SRC_ROOT / "潜夫论-汉-王符.txt").read_text(encoding="utf-8").splitlines()
    vols, cur_vol, cur_pian = [], None, None
    in_ticao = False
    for l in lines:
        t = l.strip()
        if not t:
            continue
        if t.startswith("《四库全书》提要"):
            in_ticao = True
            continue
        if in_ticao:
            if re.match(r"^卷[一二三四五六七八九十]{1,2}$", t):
                in_ticao = False
            else:
                continue
        if re.match(r"^卷[一二三四五六七八九十]{1,2}$", t):
            cur_vol = {"name": to_fan(t[1:]), "pians": []}
            vols.append(cur_vol)
            cur_pian = None
            continue
        if PIAN_RE.match(t.lstrip("　")):
            cur_pian = {"title": to_fan(strip_no(t.lstrip("　"))), "paras": []}
            if cur_vol is None:
                cur_vol = {"name": "?", "pians": []}
                vols.append(cur_vol)
            cur_vol["pians"].append(cur_pian)
            continue
        if cur_pian is not None:
            cur_pian["paras"].append(to_judu(to_fan(t)))
    return vols


def parse_shenzi():
    """慎子：8 篇（威德…逸文），篇题缩进 2~4 字无标点，正文一篇一行，夹注（校勘记）保留。"""
    lines = (SRC_ROOT / "慎子-周-慎到.txt").read_text(encoding="utf-8").splitlines()
    pians, cur = [], None
    for l in lines:
        t = l.strip()
        if not t or t in ("慎子", "周 慎到撰"):
            continue
        m = re.match(r"^([^\s，。：；]{2,6})(?:（[^）]*）)?$", t)
        if m and han_count(m.group(1)) == len(m.group(1)):
            cur = {"title": to_fan(m.group(1)), "paras": []}
            pians.append(cur)
        elif cur is not None:
            cur["paras"].append(to_judu(to_fan(t)))
    return pians


BOOKS = {
    "商君書": dict(
        parse=parse_shangjun, book="商君書", display="商君書", author="戰國·商鞅等撰",
        unit="篇", title_of=lambda p: p["title"]),
    "公孙龙子": dict(
        parse=parse_gongzilongzi, book="公孫龍子", display="公孫龍子", author="戰國·公孫龍 撰",
        unit="篇", title_of=lambda p: p["title"]),
    "道德經": dict(
        parse=parse_daodejing, book="道德經", display="道德經", author="春秋·老聃 撰",
        unit="章", title_of=lambda p: p["title"]),
    "潜夫论": dict(
        parse=parse_qianfuzhuan, book="潛夫論", display="潛夫論", author="漢·王符 撰",
        unit="卷", title_of=lambda p: p["title"], vol_book=True),
    "慎子": dict(
        parse=parse_shenzi, book="慎子", display="慎子", author="戰國·慎到 撰",
        unit="篇", title_of=lambda p: p["title"]),
}


def body_lines(spec, items):
    """items: 卷列表（vol_book）或篇列表。返回 tex 正文行。"""
    out = []
    npara = nchar = 0
    if spec.get("vol_book"):
        for v in items:
            out.append("\\juan{卷%s}{卷%s}" % (v["name"], v["name"]))
            for p in v["pians"]:
                out.append("\\pian{%s}{%s}" % (p["title"], ""))
                paras = [x for x in p["paras"] if x]
                for k, para in enumerate(paras):
                    out.append("\\hspace*{2em}%s%s" % (para, "\\\\" if k < len(paras) - 1 else "\\par"))
                    npara += 1
                    nchar += han_count(para)
    else:
        for p in items:
            out.append("\\pian{%s}{%s}" % (p["title"], ""))
            paras = [x for x in p["paras"] if x]
            for k, para in enumerate(paras):
                out.append("\\hspace*{2em}%s%s" % (para, "\\\\" if k < len(paras) - 1 else "\\par"))
                npara += 1
                nchar += han_count(para)
    return out, npara, nchar


def compile_tex(tex_path, jobname, cwd):
    # 中文 jobname 直接在 cwd 内编译（勿用 -output-directory，中文路径会失败）
    for _ in range(2):
        subprocess.run(["xelatex", "-interaction=nonstopmode", tex_path.name],
                       capture_output=True, cwd=cwd)
    import pymupdf
    pdf = pathlib.Path(cwd) / (tex_path.name[:-4] + ".pdf")
    with pymupdf.open(str(pdf)) as d:
        return len(d)


def main():
    only = sys.argv[1:] or list(BOOKS)
    for name in only:
        spec = BOOKS[name]
        outdir = BASE / name
        outdir.mkdir(exist_ok=True)
        shutil.copyfile(SEAL, outdir / "yshs.png")
        items = spec["parse"]()
        if spec.get("vol_book"):
            n_unit = len(items)
            n_pian = sum(len(v["pians"]) for v in items)
        else:
            n_unit = n_pian = len(items)
        print("%s: %d %s / %d 篇章" % (name, n_unit, spec["unit"], n_pian))

        body, npara, nchar = body_lines(spec, items)
        pre = (PREAMBLE.replace("@FONTPATH@", FONT_PATH)
                       .replace("@MAIN_FONTPATH@", MAIN_FONT_PATH)
                       .replace("@BOOK@", spec["book"])
                       .replace("@DISPLAY@", spec["display"] + "　全書")
                       .replace("@AUTHOR@", spec["author"]))
        tex = pre + "\n" + "\n".join(body) + "\n\\end{document}\n"
        texfile = outdir / ("%s.tex" % name)
        texfile.write_text(tex, encoding="utf-8")

        pages = compile_tex(texfile, name, str(outdir))
        log = (outdir / ("%s.log" % name)).read_text(encoding="utf-8", errors="ignore")
        err = len(re.findall(r"(?m)^!", log))
        miss = log.count("Missing character")
        print("  编译 %d 页 | 段 %d | 汉字 %d | Error %d | Missing %d"
              % (pages, npara, nchar, err, miss))

        # 总目
        toc = (outdir / ("%s.toc" % name)).read_text(encoding="utf-8").splitlines()
        (outdir / "mulu.toc").write_text("\n".join(toc) + "\n", encoding="utf-8")
        mulu = (pre.replace(spec["display"] + "　全書", spec["display"] + "　總目")
                .replace("\n\\tableofcontents\n", "\n" + TOC_PREAMBLE_EXTRA + "\n\\tableofcontents\n")
                + "\n" + r"\end{document}" + "\n")
        (outdir / ("%s_總目.tex" % name)).write_text(mulu, encoding="utf-8")
        mpages = compile_tex(outdir / ("%s_總目.tex" % name), name + "_mulu", str(outdir))
        print("  總目 %d 页 | 目录条目 %d" % (mpages, len(toc)))


if __name__ == "__main__":
    main()
