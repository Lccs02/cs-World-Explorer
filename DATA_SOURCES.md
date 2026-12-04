# World Explorer 数据来源

## 年度统计快照

世界银行《世界发展指标》（World Development Indicators，数据库编号 2）提供经济与人口序列。随站快照取 2000 至 2023 年，每年一条，年份是观测年份。七个下载包标注的数据库更新日期均为 2026-11-11。2024 年及之后的记录未纳入本次快照。站内浏览直接读取随包 JSON。

| 展示项 | 世界银行原始指标 | 原始单位 | 非缺失记录数（最多 5,208 条） |
| --- | --- | --- | ---: |
| 国内生产总值 | [NY.GDP.MKTP.CD](https://data.worldbank.org/indicator/NY.GDP.MKTP.CD) | 当年价美元 | 5,042 |
| 总人口 | [SP.POP.TOTL](https://data.worldbank.org/indicator/SP.POP.TOTL) | 人，年中估计 | 5,208 |
| 人均 GDP | [NY.GDP.PCAP.CD](https://data.worldbank.org/indicator/NY.GDP.PCAP.CD) | 当年价美元/人 | 5,042 |
| 城镇人口占比 | [SP.URB.TOTL.IN.ZS](https://data.worldbank.org/indicator/SP.URB.TOTL.IN.ZS) | 总人口的百分比 | 5,208 |
| 出生时预期寿命 | [SP.DYN.LE00.IN](https://data.worldbank.org/indicator/SP.DYN.LE00.IN) | 年 | 5,208 |
| 工业增加值占 GDP | [NV.IND.TOTL.ZS](https://data.worldbank.org/indicator/NV.IND.TOTL.ZS) | GDP 的百分比，工业包括建筑业 | 4,702 |
| 研发支出占 GDP | [GB.XPD.RSDV.GD.ZS](https://data.worldbank.org/indicator/GB.XPD.RSDV.GD.ZS) | GDP 的百分比 | 2,182 |

以世界银行中文元数据中的经济体为单位，按区域字段排除世界、地区及收入组等汇总项，得到 217 个经济体。使用世行经济体三字母代码连接数据，中文名称与分区取自同一目录。原表空单元格存为 JSON 的 `null`。城镇人口采用各统计机构的城乡口径。比较当年价美元序列时应考虑价格和汇率变化。[经济体目录](https://api.worldbank.org/v2/zh/country?format=json&per_page=400) · [使用条款](https://www.worldbank.org/en/about/legal/terms-of-use-for-datasets)

## 国家和地区底图

底图使用 Natural Earth 的 1:110m Admin 0 Countries。生成脚本固定到 `natural-earth-vector` 仓库的 `v5.1.2` 标签，保留源数据的多面体与内环，转换为 Equal Earth 等积投影的 SVG 路径。177 个地理要素中有 170 个可以按标识关联到本次经济统计快照。部分小型经济体在此比例尺上没有单独多边形，仍可通过数据列表访问；有边界但无匹配统计的要素保留底图形状。源数据使用公开领域授权。[数据说明](https://www.naturalearthdata.com/downloads/110m-cultural-vectors/110m-admin-0-countries/) · [固定版本的 GeoJSON](https://raw.githubusercontent.com/nvkelso/natural-earth-vector/v5.1.2/geojson/ne_110m_admin_0_countries.geojson) · [授权](https://www.naturalearthdata.com/about/terms-of-use/)

Equal Earth 投影出自 Šavrič、Patterson 与 Jenny 的 *The Equal Earth map projection*，刊于 *International Journal of Geographical Information Science*，2019 年，第 33 卷第 3 期。[论文](https://doi.org/10.1080/13658816.2018.1504949)

## 重建与核验

以下命令使用 Python 3.10 及以上版本的标准库。第一条会重新请求上游数据，世行后续修订可能改变结果。若需要保存供复核的原始压缩包和地理文件，可添加 `--cache /路径/快照目录`。已有同名下载会直接复用。

```sh
python scripts/refresh_atlas.py
python scripts/verify_atlas.py
python scripts/verify_atlas.py --online
```

本地核验检查经济体唯一性、数据维度、数值与空值类型、人口和百分比范围、地图标识、标签点边界及几何路径。在线核验从世行 JSON API 独立下载七个指标，在相同数据库修订日期下检查各经济体每个年份的数值与缺失位置。重新核验另一修订日期时应重新构建快照。
