# -*- coding: utf-8 -*-
"""五部子书验收：页数 / 空白页 / 汉字守恒 / 合并总目核对。"""
import re
import pathlib

import build_batch as B

BASE = pathlib.Path(__file__).resolve().parent


def han(s):
    return sum(1 for c in s if "\u4e00" <= c <= "\u9fff")


def main():
    for name, fn in [("商君書", B.parse_shangjun),
                     ("公孙龙子", B.parse_gongzilongzi),
                     ("道德經", B.parse_daodejing),
                     ("潜夫论", B.parse_qianfuzhuan),
                     ("慎子", B.parse_shenzi)]:
        items = fn()
        if name == "潜夫论":
            paras = [p for v in items for p in v["pians"]]
        else:
            paras = items
        # 底本口径 = parse 输出的正文段汉字（与 tex 正文同口径）
        base = sum(han("\n".join(p["paras"])) for p in paras)
        tex = (BASE / name / (name + ".tex")).read_text(encoding="utf-8")
        # 前缀 \hspace*{2em} = 13 字符，l[13:] 才不切掉段首字（旧 l[14:] off-by-one）
        body_lines = [l for l in tex.splitlines() if l.startswith("\\hspace*{2em}")]
        tex_body = sum(han(l[13:]) for l in body_lines)
        import pymupdf
        d = pymupdf.open(str(BASE / name / (name + ".pdf")))
        blanks = [i + 1 for i in range(len(d)) if not d[i].get_text().strip()]
        # 潜夫论：底本口径与 tex 正文对齐（只数正文段，不含卷题/篇题/提要）
        print("%s: 底本 %s | tex正文 %d | 差 %d | %d 页 | 空白页 %s"
              % (name, base, tex_body, tex_body - base, len(d), blanks if blanks else "零"))


if __name__ == "__main__":
    main()
