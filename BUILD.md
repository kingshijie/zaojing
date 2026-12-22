# 隆福寺天宫藻井 · 可重建源文件

[发布页](https://github.com/kingshijie/zaojing/releases/latest) 中的 `Longfu_Tiangong.blend` 可直接打开并编辑。这个仓库供改动生成参数、检查构造或重新建模时使用。它包含 Blender Python 脚本、经过曲面配准的色彩及深度采样、星图折线和布光参数。研究用的网页、整张照片和视频未随包拷贝。代码从处理好的离散采样起步。

## 运行

使用 **Blender 5.3.1**，可执行文件需支持 Cycles。用 Blender 自带的 Python 与 NumPy 即可。克隆或解压后，进入有 `scripts/`、`research/` 的目录。以下命令适用 macOS 的终端。其他平台请把第一行改为本机 Blender 路径，并按所用终端的语法设置环境变量。默认新建工程和审计表写入 `rebuild/`。

```sh
BLENDER="/Applications/Blender.app/Contents/MacOS/Blender"
mkdir -p rebuild/audit
LF_STRIDE=1 LF_EDITIONS=1 LF_THREADS=10 LF_BLEND=rebuild/Longfu_Tiangong.blend \
  "$BLENDER" --background --factory-startup --python-exit-code 1 -P scripts/build.py

LF_REPORT=rebuild/audit LF_STRICT=1 LF_TOPO=rebuild/audit/topology.json \
  "$BLENDER" --background --factory-startup --python-exit-code 1 --threads 2 \
  rebuild/Longfu_Tiangong.blend -P scripts/validate.py -P scripts/audit_editions.py -P scripts/topology.py
```

渲染例子选第 02 和第 27 张。可把路径换为[发布页](https://github.com/kingshijie/zaojing/releases/latest) 中的主工程。脚本在调用 Blender 后只改动内存中的场景，输出到指定路径。保留末尾的下划线，它后面会接两位图号。未设置 `LF_VIEWS` 就会逐图渲染 30 张，耗时较长。

```sh
LF_THREADS=11 LF_VIEWS=2,27 LF_SKIP=1 LF_RENDER=rebuild/renders/Longfu_ \
  "$BLENDER" --background --factory-startup --python-exit-code 1 \
  rebuild/Longfu_Tiangong.blend -P scripts/render.py
```

| 开关 | 含义 |
|---|---|
| LF_STRIDE | 保持 1 对应完整雕花密度。较大值可用作低密度试模，会改变局部几何和边缘 |
| LF_BLEND | 生成文件路径。请使用新路径，同名文件会被覆盖 |
| LF_THREADS | 批渲染的 CPU 线程数。文件内各场景平常使用自动线程数 |
| LF_SKIP | 设成 1 时，已存在且文件头的分辨率、位深符合目标的 PNG 会跳过。修改模型后请另设目标目录 |
| LF_WIDTH、LF_SPP | 仅用于设定批渲染的宽度和采样上限。不设时沿用工程各场景的数值 |
| LF_ERR、LF_MIN | 自适应采样的阈值、采样下限 |
| LF_REPORT、LF_TOPO | 建模及场景审计的文件夹、网格检查 JSON 路径 |

## 修改入口

| 目标 | 脚本及数据 |
|---|---|
| 单位、装配及视窗 | `scripts/build.py`、`geom.py`、`inside.txt` |
| 六层主体、雕纹、阳马和画板 | `foundations.py`、`shells.py`、`cornice.py`、`ground.py` |
| 楼阁、连廊、斗栱和瓦作 | `palaces.py`、`corners.py`、`joinery.py`、`roofs.py`、`appliques.py` |
| 两段吊铁与贯穿口 | `hangers.py`、`bore.py`、`drill.py`、`check_channels.py` |
| 四角力士、甲衣与垂带 | `guardians.py`、`regalia.py` |
| 展架和天花 | `surround.py`、`brocade.py`、`fascia.py` |
| 天文图 | `heavens.py`、`research/data/stars.json`、`glyphs.npz`、`skybackground.npz` |
| 材质与顶点颜料 | `paint.py`、`geom.py` 中的 `mesh_np`、`research/data/*.npz` |
| 图版、相机、曝光与灯光 | `editions.py`、`plates.py`、`studio.py`、`research/data/studio.json` |
| 网格清理与复核 | `clean.py`、`topology.py`、`validate.py`、`audit_editions.py` |

空间单位为米。以 −Y 为仰视上方，绕 +Z 旋转，点位换算为 `(r sin θ, −r cos θ, z)`。星点的 `stars` 数据列依次为 X、Y、估计半径和候选排序分。`links` 数组使用从零开始的下标，图录内对应的 CSV 以 1 起号。`score` 表示摹本连线的图像响应，不能解读成考古置信概率。大部分 NPZ 内的 `rgb` 为 8 位采色，`h` 为归一化后量化为 16 位的雕纹起伏，实体起伏量由不同部位的脚本另定。纹样采样含对不清晰部分的推定，不能当作文物原始测量数据。

工程构建会重置**当前 Blender 进程**的场景，请使用单独的后台进程。复建后的工程应有 30 个场景、68 组楼阁、4 尊力士和 1,420 个星点。Blender 生成的数据块编号、压缩结果、平台浮点运算与采样噪声可能改变文件哈希。核验构造请比较审计报告，检查源文件用仓库根目录的清单，检查下载工程用发布页的同名清单。

## 生成楼阁独立工程

在同一终端中保持上文的 BLENDER 路径设置。输入为已生成的主工程，输出目录必须可写。若目录下有同名文件，脚本会停止，改用另一个输出路径即可。

~~~sh
LF_INPUT=rebuild/Longfu_Tiangong.blend LF_GRID=rebuild/Longfu_Pavilions.blend \
  LF_GRID_REPORT=rebuild/audit/pavilion-bounds.json \
  "$BLENDER" --background --factory-startup --python-exit-code 1 -P scripts/build_grid.py
~~~

## 检查完整性

在仓库根目录运行以下任一命令，核验脚本、数据与网页文件。下载了 Releases 中的三个文件及校验清单后，也可在其所在目录执行相同命令。只下载单个文件时，请从清单中选取对应行。

~~~sh
# macOS
shasum -a 256 -c SHA256SUMS.txt
# Linux
sha256sum -c SHA256SUMS.txt
~~~

网页使用的 AVIF 图片需要支持该格式的浏览器。浏览本地发布版无需构建前端或启动服务。首组实物对照随图录提供，六个补充角度需要连接各自的原站。
