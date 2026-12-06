# 設計參考庫

知名品牌 DESIGN.md 檔案合集，供造空間及儀表板時取用。

## 來源

- 上游：[VoltAgent/awesome-design-md](https://github.com/VoltAgent/awesome-design-md)，MIT 授權
- 複製時上游提交：`dd50aa80080529ed23ef8e5a908e3fbd298ce625`
- 共 134 份，全部收錄，未經篩選

## 用途

造空間／儀表板時，助理按空間風格取用相應品牌的 DESIGN.md，再以 diagram-design 按該品牌設計語言生成介面。

## 結構

- `design-md/<品牌>/DESIGN.md`：各品牌的設計語言分析（色彩、字體、間距、元件、語氣等）
- 品牌名稱與上游一致

## 選用原則

- 檔案全部收錄，不預先篩選；選用時才按空間挑選
- 日後上游有新增品牌，可再補入

## 工具

造空間時可用的開源工具（2026-12-06 陳先生決定採用以下三項；Chart.js、AdminLTE、awesome-design-systems 未採用）：

- [Apache ECharts](https://github.com/apache/echarts)（67,879 星，2013 年，Apache-2.0）：功能最強的互動圖表庫，適合數據密集的儀表板
- [Tabler](https://github.com/tabler/tabler)（42,194 星，2018 年，MIT）：免費 HTML 儀表板 UI 套件，版面及元件齊全
- [Lucide](https://github.com/lucide-icons/lucide)（26,307 星，2020 年，ISC）：2,000 多個向量圖示，空間按鈕及標示可用
