# 华夏总谱 · 演示目录

`demo/` 是一套自包含的演示：6 个静态页面 + 全套模拟数据 + 图片素材，双击 HTML 就能打开，无外部依赖。数据全部虚构，主谱是「怀宁何氏族谱·何家渡股」，世系示例 35 人、跨六世。

**页面内容全部从数据读取**：`data/bundle.js` 把 JSON 打包成 `window.DEMO_DATA`，`assets/data.js` 提供按 ID 查询人物的接口。因此同一套页面加不同 URL 参数就能看到不同姓氏、谱书和人物。

## 页面与 URL 参数

| 文件 | 参数 | 说明 |
| --- | --- | --- |
| `index.html` | — | 首页：12 姓氏、38 部谱、109 人物的统计和入口，底部展示 3 位有真实照片的人物，均从数据生成 |
| `surname.html` | `?id=he` | 姓氏页：`id` 是姓氏 ID（he / wang / zhang …），列出该姓谱书 |
| `genealogy.html` | `?id=he-2024` | 谱书页：`id` 是谱书 ID，显示概览、卷次和该谱人物举例 |
| `tree.html` | `?root=p0009&depth=3` | 世系图：35 人跨六世，节点链接带人物 ID；`root`/`depth` 切分支视图 |
| `person.html` | `?id=he-2024-p0009` | 人物页：生平、自传、照片、影像、他人评价、亲属关系、来源；也接受短 ID `?id=p0009`。真人 demo 看 `?id=wang-2024-p0002`（男帅哥）、`?id=wang-2024-p0001`（美女） |
| `search.html` | `?q=何廷芳&id=he&book=he-2024` | 检索页：从 109 人里按姓名/字/籍贯过滤，结果链接带人物 ID |
| `about.html` | — | 关于页：为什么做电子谱、能看什么、谁维护谁修改、隐私口径、演示说明 |

无参数时：`person.html` 显示 109 人索引，其余页面给出默认示例。无效 ID 会显示「没有找到」提示并给返回链接。

页面依赖 `assets/style.css`、`assets/data.js`、`assets/app.js` 和 `data/bundle.js`，均已放在本目录；`www/demo/` 保留写死版本的同版页面，内容未随之改动。

## 生成的数据

| 文件 | 内容 | 条数 |
| --- | --- | --- |
| `data/lineage.json` | 世系树原始结构（从 `assets/app.js` 的 `treeData` 导出） | 35 节点 |
| `data/surnames.json` | 姓氏索引 | 12 |
| `data/genealogies.json` | 谱书元信息、卷次目录 | 38 |
| `data/persons.json` | 人物条目 | 109 |
| `data/relations.json` | 父子、子女、配偶关系 | 177 |
| `data/sources.json` | 卷次、页码、引文 | 109 |
| `data/media.json` | 照片、影像、头像索引（含真实演示素材与模板图） | 367 |
| `data/memoirs.json` | 自传 / 自述 | 109 |
| `data/evaluations.json` | 他人评价 | 111 |
| `data/users.json` | 认领人、录入员、审核员、访客 | 4 |
| `data/manifest.json` | 各集合条数与生成说明 | — |
| `data/bundle.js` | 上述 JSON 打包成的 JS，供页面在 `file://` 下同步读取 | 147 KB |

`data/bundle.js` 由生成脚本自动产出，不要手改；重新生成 JSON 后会同步更新。

主谱 `he-2024` 的 35 个人物 ID 与世系树一一对应，例如 `he-2024-p0009` 是何廷芳。其余每部谱生成 2 个示例人物。

## 重新生成

```bash
python3 tools/generate_demo_data.py
```

脚本从 `data/lineage.json` 读取世系树，其余数据按名字的确定性哈希生成，重复运行结果一致。生成物会覆盖 `data/` 下的 JSON 和 `assets/` 下的 SVG。

## 图片素材

本目录有两套图片，用途不同：

- **`assets/avatars/` 与 `assets/photos/`**：按「模板 + 名字 + 颜色」生成的 SVG，对应 `media.json` 的记录，不消耗图片生成积分。**分男女版**：男版用冷色（黛青、靛蓝、苍绿、竹青），女版用暖色（藕荷、柿红、秋香、檀色），图上角标「男 / 女」。109 个人物每人都有 1 张模板头像和 2 张照片墙图（家族合影、谱页示意），点开任意人物都能看到照片。
  - 名字取 MD5 前 8 位，映射到中式色板中的一种颜色（赭石、朱砂、黛青、竹青、秋香、月白、檀色、松花、藕荷、苍绿、柿红、靛蓝）。同名同色，不同名字颜色不同。
  - 头像：圆形底色 + 名字首字 + 颜色名，120×120。
  - 照片：矩形边框 + 类型标签（肖像 / 合影 / 谱页 / 影像）+ 名字 + 说明。谱页用竖线纹理，合影和影像用横版，影像带播放三角。
  - 路径写在 `media.json` 的 `src` 字段，相对 `demo/` 目录。
- **`assets/media/`**：AI 生成的真实演示素材，带「AI生成」水印，非真实历史影像。
  - 男女 demo：`demo-male.png` / `demo-female.png` 两张真人肖像，各配一段 6 秒假视频 `demo-male.mp4` / `demo-female.mp4` 和封面 `demo-male-cover.jpg` / `demo-female-cover.jpg`，挂在 `wang-2024-p0002`（男）、`wang-2024-p0001`（女）。
  - 老照片组：`portrait.png` / `family.png` / `genealogy-page.png` 和 8 秒短片 `family-story.mp4`（封面 `family.png`），挂在何廷芳 `he-2024-p0009`，同人物的模板图也保留（ID 带 `-tpl`），两套都不删。
  - 人物页按 `src` 后缀渲染：`.mp4` 用播放器并读 `poster` 封面，图片进照片墙，点开放大。其余人物用男女版模板图。

## 与页面的对应

| 页面 | 用到的数据 |
| --- | --- |
| 首页 `index.html` | `surnames.json` + `genealogies.json`；38 部谱的统计由数据得出 |
| 姓氏页 `surname.html` | `genealogies.json` 按 `surname_id` 过滤 |
| 谱书页 `genealogy.html` | `genealogies.json` 的 `volumes` + `persons.json` 的支派 |
| 世系页 `tree.html` | `lineage.json`；分支视图的 `root` 即人物 ID |
| 人物页 `person.html` | `persons.json` + `media.json` + `memoirs.json` + `evaluations.json` + `sources.json` + `relations.json`；媒体文件取自 `assets/media/` |
| 检索页 `search.html` | `persons.json` 按 `name` / `alias` / `native_place` 过滤 |

页面通过 `assets/data.js` 的 `DemoDB` 查询数据：按人物 ID（全 ID 或 `p0009` 短 ID）取人，并聚合其关系、媒体、自传、评价和来源。关系数据里父子关系正反各存一条，查询层按人物去重后展示。`relations.json` 的配偶记录用 `target_name` 存文本，没有对应人物 ID。

## 隐私字段

`persons.json` 里每条记录都有 `visibility`。本示例按「故去 50 年」规则计算：故去满 50 年为 `public`，否则为 `registered`。发布时只导出 `public`，`contacts` 和 `private` 字段预留但示例中未使用。这与仓库根目录 README 的隐私设计一致。

页面首页写的「12,680 条世系」是展示用的示意数字，本数据集是缩版（109 人）。
