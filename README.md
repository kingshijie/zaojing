# 天宫藻井 · 隆福寺万善正觉殿明间

[浏览交互图录](https://kingshijie.github.io/zaojing/)　·　[实物与渲染对照](https://kingshijie.github.io/zaojing/compare.html)　·　[下载 Blender 工程](https://github.com/kingshijie/zaojing/releases/latest)　·　[复建依据](https://kingshijie.github.io/zaojing/notes.html)

[![隆福寺天宫藻井数字复建，仰视 4K 成片画面。点击可以拖动分界线对照实物。](docs/assets/film.jpg)](https://kingshijie.github.io/zaojing/compare.html)

北京古代建筑博物馆收藏的这座明代藻井，外方内圆。六层井架之间立着 68 座楼阁，四角有力士托举，最深处是一幅星图。这个项目用 Blender Python 重建它在展厅中的样貌，保留素木补配与旧彩的差异。

## 从哪里看

| 想看什么 | 入口 |
| --- | --- |
| 实物与模型有哪些差别 | [拖动分界线、叠合或并排看](https://kingshijie.github.io/zaojing/compare.html) · [广角轮廓复核](https://kingshijie.github.io/zaojing/compare.html#wide) |
| 楼阁的位置、屋顶和构造 | [按层查找 68 座楼阁](https://kingshijie.github.io/zaojing/pavilions.html) · [屋顶平面图](docs/audit/roof-plan.svg) |
| 井架如何层层收分 | [六层分解](https://kingshijie.github.io/zaojing/#29) · [中心纵剖](https://kingshijie.github.io/zaojing/#30) · [四角力士](https://kingshijie.github.io/zaojing/#28) |
| 明镜上的星图 | [查看 1,420 个星点与 1,198 条拟合连线](https://kingshijie.github.io/zaojing/stars.html) |

## 下载与编辑

| 文件 | 内容 |
| --- | --- |
| [Longfu_Tiangong.blend](https://github.com/kingshijie/zaojing/releases/download/v1.0.0/Longfu_Tiangong.blend) · 939 MB | 完整可编辑模型、材质、灯光和 30 个 Cycles 场景。场景选择器可切换机位，按 F12 渲染 |
| [Longfu_Pavilions.blend](https://github.com/kingshijie/zaojing/releases/download/v1.0.0/Longfu_Pavilions.blend) · 64 MB | 楼阁独立工程，场景 A 等比例分列，场景 B 显示实际装配位置 |
| [Longfu_Tiangong_web.zip](https://github.com/kingshijie/zaojing/releases/download/v1.0.0/Longfu_Tiangong_web.zip) | 解压后打开 `index.html`。11 幅主图、楼阁索引、星图和首组实物对照可离线浏览 |
| [SHA256SUMS.txt](https://github.com/kingshijie/zaojing/releases/download/v1.0.0/SHA256SUMS.txt) | 上述三个下载文件的 SHA-256 校验值 |

两份工程都在 Blender 5.3.1 下复开检查过。主工程包含 518 份独立网格，展开实例后约 1.17 亿个三角面，无外部模型库或图片纹理依赖。只看楼阁可先下载较小的独立工程。

## 用代码重建

```sh
git clone https://github.com/kingshijie/zaojing.git
cd zaojing
```

[构建指南](BUILD.md) 给出了生成主工程、重建楼阁、校验几何和指定场景渲染的命令。直接打开 `docs/index.html` 即可预览本地图录。GitHub Pages 从 `main` 分支的 `/docs` 发布。

- [scripts/](scripts/) 包含几何、材质、布光、相机和检查脚本。
- [research/data/](research/data/) 包含处理后的雕纹起伏、色彩、星图与布光数据。
- [docs/audit/](docs/audit/) 收录[模型检查](docs/audit/scene-audit.json)、[场景检查](docs/audit/editions.json)、[楼阁检查](docs/audit/pavilion-check.json)和[资料来源](docs/audit/sources.csv)。

## 复建范围

这是个人研究项目。尺寸与形制参考李小涛《馆藏隆福寺藻井的修复与陈列》、建筑图示、公开展陈照片和影像。模型六层井体通高约 3.14 米，另有资料写约 4 米，起算范围及实物通高仍待现场测绘确认。雕纹刻深、隐蔽构造、部分残彩和星位含推定，详见[复建记录](https://kingshijie.github.io/zaojing/notes.html)。

本项目未经馆方逐件校核，不能直接作为文物修缮、施工或打印文件。制作实体样件前需检查壁厚、封闭性和装配连接。欢迎在 [Issues](https://github.com/kingshijie/zaojing/issues) 中附上图版号、楼阁编号或星点序号及可核对的出处。

## 使用许可

建模脚本和网页程序采用 [MIT 许可证](LICENSE)。模型、图像、研究数据与第三方资料的权利说明见 [NOTICE.md](NOTICE.md)。
