# 商君書 · 竖排句读本

> 本仓库属 **[集贤古籍工程](https://github.com/jixian-guji)**（`jixian-guji` 组织）的成员工程之一。
> 参与排版 / 验收 / 提交规范见 [CONTRIBUTING.md](CONTRIBUTING.md) 与 [工程总览](工程总览.md)（组织通用件）。

用 XeLaTeX + `xeCJK` + `flowfram`（`zhvt-classic`）排版的《商君書》竖排本，26 篇，单卷 + 独立总目。成品为筒子页（双半叶）装帧风格：竖排右起、宫墙红版框与书口、书口钤印与章题、圆圈句读、篇名独占列。

## 成品（均在 `成品/`）

| 文件 | 内容 | 页数 |
|---|---|---|
| `商君書.pdf` | 全书正文 | 56 页 |
| `商君書_總目.pdf` | 26 篇标目独立总目 | 3 页 |

另附 `预览_封面.png`、`预览_目录页.png`、`预览_正文页.png`。

## 目录结构

```
成品/       正文 PDF + 独立总目 PDF + 预览图
源码/       LaTeX 源文件 + mulu.toc + 钤印图
模板/       yshs.png（书口朱印）
生成脚本/   build_batch.py（五部统一生成器）+ verify_batch.py（验收）
```

## 底本与整理

- 底本取自 vRain 抓取的《商君書》原文（26 篇，法家代表作，约 1.98 万字，底本为繁体直录，单卷排成 56 页。）
- 商君書底本含 7 处「──」破折号，统一转圆圈句读；PUA 造字残留转 □。
- 标点改为传统圆圈句读：`。：！？` → 圆圈（悬挂，`\ju`），`，；` → 顿点（悬挂，`\dou`），现代引号/书名号/括号删去。
- 简体底本（公孙龙子 / 潜夫论 / 慎子）经 opencc s2t 转繁体。

## 版式与验收

- 宫墙红 `#9A2E2E` 版框，书口钤印用 class 原生 `title` 框随鱼尾走；18pt 章题 / 16pt 页码居中；篇名宫墙红独占列。
- 书口章题随篇题同步（`\pian` 命令内 `\tl_set:Nn \l__zhvt_chapter_title_tl`）。
- 全量验收：Error 0 / Missing character 0 / 空白页 0；正文汉字守恒零差（底本口径 = tex 正文口径）。

## 重编方法

```bash
"C:/Users/Administrator/.workbuddy/binaries/python/envs/default/Scripts/python.exe" 生成脚本/build_batch.py 商君書
```

需本机安装 XeLaTeX、`zhvt-classic.cls`、GenRyuMin2TW 字体及 Python 依赖 `opencc`、`pymupdf`；底本 `C:/git/core-books/子书/商君書.txt` 不入库（版权口径），换机重编需自备底本放入该路径。

## 底本与版权

- 《商君書》原文属公有领域；仓库源码与成品 PDF 以 CC BY-NC-SA 4.0 授权发布，详见 [LICENSE](LICENSE)。
- `zhvt-classic.cls` 版权归原作者所有，按其自有声明授权。
- 底本 `.txt` 一律不入库。
