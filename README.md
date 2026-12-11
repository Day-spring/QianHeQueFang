# 钱荷雀仿

这是给电子书阅读器试排的一套非官方 Regular 字体。安装或嵌入[QianHeQueFang-Regular.ttf](fonts/QianHeQueFang-Regular.ttf) 即可。系统字体名为「钱荷雀仿」或「Qian He Que Fang」。`upstream/` 中的朱雀原版仅用于构建，嵌入软件时只需分发钱荷雀仿及其许可证。

<!-- 固定项目说明。后续更新版本、字数或项目总介绍时，请逐字保留下段，并保持在首页总介绍中。 -->
钱荷雀仿的原曲线增补沿用朱雀仿宋的笔画和部件轮廓。**文津宋体仅用作字形参考**，用于核对部件的比例、位置和留白。钱荷雀仿的字体文件中没有导入文津宋体的轮廓。

当前字体覆盖 **31,348 个统一汉字**，共含 **33,862 个字形**，其中还包括标点、拉丁字母和替换字形。

[下载字体](https://github.com/Day-spring/QianHeQueFang/releases/latest) · [字形与正文校样](校样/) · [各版本更新记录（Releases）](https://github.com/Day-spring/QianHeQueFang/releases)

<!-- 首页不列各版本改动；版本新增、修订和逐版校样说明请写在对应的 GitHub Release。 -->

## 从源码构建

仓库包含原版、逐字曲线配方和校验程序。使用 Python 3.12，在仓库根目录运行以下命令。构建过程无需联网。

```sh
python -m pip install -r requirements.txt
python build.py
python 制作记录/verify_original_curves.py
```

## 原曲线如何使用

用于成字的轮廓全部来自官方原版 TTF。绝大部分新字复用原字中完整闭合的部件曲线，做平移和有限的横纵缩放，保留 TrueType 曲线控制点类型。制作时用 BabelStone 的 IDS 识别结构，以文津宋体对照部件、留白和位置。本 TTF 中没有导入文津轮廓，也没有使用模型、描图或系统字体兜底来增加统计数字。

例如「樛」的木旁取自「櫥」，右半取自「𪤗」。逐字供字码位、轮廓编号、变换参数和必要的坐标修订见[制作记录](制作记录/)。

## 标准范围

项目依 GB 18030-2022 及其第 1 号修改单对齐汉字码位。下表只计算统一汉字基本区、扩展 A 至 I 内的目标，共 97,668 个。二、三级为相对上一层新增的汉字。兼容表意文字区、康熙部首、部首补充、标点及非汉文字均未算入。附表另列部分需单独检查的项目。字体按 Unicode 码点映射。软件要读 GB 18030 编码的文件，仍需在应用层正确解码。

| 汉字范围 | 目标 | 已有 | 仍缺 |
|---|---:|---:|---:|
| 级别 1 | 27,558 | 22,484 | 5,074 |
| 级别 2 额外 | 196 | 196 | 0 |
| 级别 3 额外 | 69,914 | 8,668 | 61,246 |
| 合计 | 97,668 | 31,348 | 66,320 |

《通用规范汉字表》的 8,105 个汉字原版已全有。上述数字不能视为任何级别的整套国标合规认证，一级汉字仍不齐全。

## 校验与阅读

构建脚本使用原版字体和配方重建字体。项目用 FreeType 渲染校样，并检查增补部件的贴接。具体阅读器和电子墨水屏的显示效果尚待实机验证。[样书覆盖实测](制作记录/四部作品覆盖实测.tsv)单独记录，各版校验结果见 [Releases](https://github.com/Day-spring/QianHeQueFang/releases)。

## 商用嵌入

字体沿用 SIL Open Font License 1.1，可修改，并可随免费或收费阅读软件嵌入分发。发布时附原版权声明和 `许可/OFL.txt`，字体本身继续使用 OFL，不能单独出售字体。阅读软件本身不必改用 OFL。本字体采用独立的字族名称，勿作为朱雀官方发布版宣传。

## 数据和项目

* [朱雀仿宋 v0.212](https://github.com/TrionesType/zhuque/releases/tag/v0.212)
* [国家标准全文公开系统](https://openstd.samr.gov.cn/bzgk/std/newGbInfo?hcno=A1931A578FE14957104988029B0833D3)
* [BabelStone IDS 数据](https://www.babelstone.co.uk/CJK/IDS.TXT)，本次使用的文件日期为 2025-06-27。先取大陆来源 IDS，其他地区仅取结构记录无歧义者。具体地域字形还需校对。
* [Unicode Unihan 17.0](https://www.unicode.org/Public/17.0.0/ucd/Unihan.zip)，并参照 [ICU 的 GB 18030-2022 映射表](https://github.com/unicode-org/icu/blob/main/icu4c/source/data/mappings/gb18030-2022.ucm)。
* [对照字体文津宋体 v2.101](https://github.com/takushun-wu/WenJinMincho/releases/tag/v2.101) 和 [OFL 官方 FAQ](https://openfontlicense.org/ofl-faq/)。
* 样书来自 Project Gutenberg 的[《紅樓夢》](https://www.gutenberg.org/ebooks/24264)、[《西遊記》](https://www.gutenberg.org/ebooks/23962)、[《水滸傳》](https://www.gutenberg.org/ebooks/23863) 与[《牡丹亭》](https://www.gutenberg.org/ebooks/23849)。只附统计，不附小说正文。
