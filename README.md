# 钱荷雀仿 v0.103

这是面向电子书阅读和排版的一套非官方 Regular 字体。安装或嵌入 [QianHeQueFang-Regular.ttf](fonts/QianHeQueFang-Regular.ttf) 即可。系统字体名为「钱荷雀仿」或「Qian He Que Fang」。`upstream/` 中的朱雀原版仅用于构建，嵌入软件时只需分发钱荷雀仿及其许可证。

<!-- 固定项目说明。后续更新版本、字数或项目总介绍时，请逐字保留下段，并保持在首页总介绍中。 -->
钱荷雀仿的原曲线增补沿用朱雀仿宋的笔画和部件轮廓。**文津宋体仅用作字形参考**，用于核对部件的比例、位置和留白。钱荷雀仿的字体文件中没有导入文津宋体的轮廓。

朱雀仿宋 v0.212 原有 11,291 个统一汉字。钱荷雀仿 v0.102 收录 24,097 个，v0.103 增补 6,910 个，现覆盖 **31,007 个统一汉字**。字体共 33,521 个 glyph，计入标点、拉丁字母和替换字形等。

[v0.103 正式发行](https://github.com/Day-spring/QianHeQueFang/releases/tag/v0.103) · [下载 TTF](https://github.com/Day-spring/QianHeQueFang/releases/download/v0.103/QianHeQueFang-Regular.ttf) · [下载完整包](https://github.com/Day-spring/QianHeQueFang/releases/download/v0.103/QianHeQueFang-v0.103.zip) · [SHA-256 校验值](https://github.com/Day-spring/QianHeQueFang/releases/download/v0.103/SHA256SUMS.txt) · [下载许可证](https://github.com/Day-spring/QianHeQueFang/releases/download/v0.103/LICENSE)

## v0.103 增补了哪些字

本轮针对项目对齐的 GB 18030-2022 一级缺字，试拼 11,250 字，生成 7,105 份部件配方。轮廓筛查剔除 195 个部件相交的候选，实际收录 **6,910 字**。新增轮廓来自朱雀仿宋及此前用其曲线增补的字形。

从本版收录字中抽查 10 字，比较 256 px 和 22 px 的显示。7 字结构可辨，「䋵」「囯」「籙」的部件间距或阅读字号表现仍需复核。抽查也记录了「䋵」的修形前后效果。

![钱荷雀仿 v0.103 新增字抽查校样](校样/v0.103-新增字抽查.png)

[v0.103 发行说明](releases/v0.103.md) · [v0.102 第二轮收录字校样](校样/第二轮全部收录字.png) · [第一轮校样](校样/正文实排.png)

## 从源码构建

仓库包含原版、逐字曲线配方和校验程序。使用 Python 3.12，在仓库根目录运行以下命令。装好依赖后，构建与校验可以离线运行。

```sh
python -m pip install -r requirements.txt
python build.py
python 制作记录/verify_original_curves.py
```

## 原曲线如何使用

用于成字的轮廓全部来自官方原版 TTF。绝大部分新字复用原字中完整闭合的部件曲线，做平移和有限的横纵缩放，保留 TrueType 曲线控制点类型。先前七字中「𠮷」按其上下横长短关系调整了「吉」的部分控制点。制作时用 BabelStone 的 IDS 识别结构，以文津宋体对照部件、留白和位置。本 TTF 中没有导入文津轮廓，也没有使用模型、描图或系统字体兜底来增加统计数字。

例如「樛」的木旁取自「櫥」，右半取自「𪤗」。第一轮的来源见 `制作记录/新增字来源.tsv` 和 `制作记录/recipes.json`。第二轮的 v0.101 供字、轮廓序号和坐标变换见 `制作记录/第二轮收录字.tsv` 和 `制作记录/round2.json`。本版的 6,910 份部件配方见 [v0.103 一级增补记录](制作记录/level1-v0.103.json)。配方保留到原始轮廓编号和变换参数，便于回滚或精修。

## 标准范围

本版依 GB 18030-2022 及其第 1 号修改单对齐汉字码位。下表只计算统一汉字基本区、扩展 A 至 I 内的目标，共 97,668 个。二、三级为相对上一层新增的汉字。兼容表意文字区、康熙部首、部首补充、标点及非汉文字均未算入。附表另列部分需单独检查的项目。字体按 Unicode 码点映射。软件要读 GB 18030 编码的文件，仍需在应用层正确解码。

| 汉字范围 | 目标 | 已有 | 仍缺 |
|---|---:|---:|---:|
| 级别 1 | 27,558 | 22,143 | 5,415 |
| 级别 2 额外 | 196 | 196 | 0 |
| 级别 3 额外 | 69,914 | 8,668 | 61,246 |
| 合计 | 97,668 | 31,007 | 66,661 |

《通用规范汉字表》的 8,105 个汉字原版已全有。上表为统一汉字码位覆盖统计。一级仍缺 5,415 字。

## 校验与阅读

v0.102 的旧字形顺序、轮廓、字宽和码位映射均已逐项核对。v0.103 的新增码位与 6,910 份收录配方逐一对应。新增字均在 FreeType 下通过 18、22、26 px 的非空渲染检查，并区分实际字形与缺字框。字形目视检查的范围见本页 10 字校样。具体阅读器和电子墨水屏的显示效果尚待实机验证。

以下保留 v0.102 的样书静态覆盖记录，计入同一缺字在正文中的每次出现。范围为正文中的汉字码位。不同版本、繁简转换和校勘用字会影响结果。

| 样本 | 朱雀原版缺字出现次数 | v0.102 缺字出现次数 |
|---|---:|---:|
| 紅樓夢 | 70 | 42 |
| 西遊記 | 1,629 | 389 |
| 水滸傳 | 678 | 343 |
| 牡丹亭 | 369 | 4 |

## 商用嵌入

字体沿用 SIL Open Font License 1.1，可修改，并可随免费或收费阅读软件嵌入分发。发布时附原版权声明和 `许可/OFL.txt`，字体本身继续使用 OFL，不能单独出售字体。阅读软件本身不必改用 OFL。对外发布时使用「钱荷雀仿」字族名称。

## 数据和项目

* [朱雀仿宋 v0.212](https://github.com/TrionesType/zhuque/releases/tag/v0.212)
* [国家标准全文公开系统](https://openstd.samr.gov.cn/bzgk/std/newGbInfo?hcno=A1931A578FE14957104988029B0833D3)
* [BabelStone IDS 数据](https://www.babelstone.co.uk/CJK/IDS.TXT)，本次使用的文件日期为 2025-06-27。先取大陆来源 IDS，其他地区仅取结构记录无歧义者。具体地域字形还需校对。
* [Unicode Unihan 17.0](https://www.unicode.org/Public/17.0.0/ucd/Unihan.zip)，并参照 [ICU 的 GB 18030-2022 映射表](https://github.com/unicode-org/icu/blob/main/icu4c/source/data/mappings/gb18030-2022.ucm)。
* [对照字体文津宋体 v2.101](https://github.com/takushun-wu/WenJinMincho/releases/tag/v2.101) 和 [OFL 官方 FAQ](https://openfontlicense.org/ofl-faq/)。
* 样书来自 Project Gutenberg 的[《紅樓夢》](https://www.gutenberg.org/ebooks/24264)、[《西遊記》](https://www.gutenberg.org/ebooks/23962)、[《水滸傳》](https://www.gutenberg.org/ebooks/23863) 与[《牡丹亭》](https://www.gutenberg.org/ebooks/23849)。只附统计，不附小说正文。
