# 交通事故责任辅助研判平台

录入事故要素后，本地文本分类模型匹配适用法规与参考案例，低置信度交由交警复核研判。

界面使用 Vue 3 + Vite + TypeScript，服务使用 FastAPI（Python）。
两边各自独立启动，前端 dev server 已关掉自动打开页面，启动后按终端打印的地址手工打开。

## 目录结构

```text
.
├── frontend/                 Vue 3 + Vite + TypeScript 前端
│   ├── src/views/WorkbenchView.vue|tsx  全部模块共享工作台
│   ├── src/data/modules.ts              18个业务模块配置
│   ├── src/api/              统一请求封装
│   └── vite.config.ts        dev server 配置（open: false）
├── backend/                  FastAPI（Python） 后端
│   ├── app/routers/resource.py  通用查询/导出/登记/动作接口
│   ├── app/services/<key>.py    每个模块独立领域逻辑
│   ├── app/services/base.py     共享服务骨架
│   └── app/store.py          内存数据仓库与示例数据
├── .gitignore
└── docker-compose.yml
```

## 启动

### 后端

```bash
cd backend
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
./run.sh
```

健康检查：`curl http://127.0.0.1:8000/api/health`

### 前端

```bash
cd frontend
npm ci
npm run dev
```

前端默认监听 `http://127.0.0.1:5173/`，dev server 不会自动打开浏览器，
需要自己访问。`/api` 由 vite 代理到后端 `http://127.0.0.1:8000`。

## 业务模块

| 模块 | 目录 | 业务对象 | 主要字段 |
| --- | --- | --- | --- |
| 事故登记 | `accident` | 事故案件 | 案件编号、发生时间、发生地点 |
| 车辆信息 | `vehicle` | 涉事车辆 | 案件编号、车牌号、车辆类型 |
| 当事人信息 | `party` | 当事人 | 案件编号、姓名、证件号 |
| 证据管理 | `evidence` | 证据材料 | 案件编号、证据类型、文件路径 |
| 法规库 | `lawlib` | 法规条目 | 法规名称、条款编号、条款内容 |
| 案例库 | `caselib` | 参考案例 | 案例编号、案例名称、事故类型 |
| 法规匹配 | `match` | 匹配结果 | 案件编号、匹配法规、匹配置信度 |
| 责任预测 | `liability` | 责任分析 | 案件编号、预测责任方、责任比例 |
| 相似案例 | `similar` | 相似检索 | 案件编号、相似案例编号、相似度 |
| 人工研判 | `review` | 研判记录 | 案件编号、研判人、研判意见 |
| 研判分派 | `assign` | 分派单 | 任务编号、案件编号、指派原因 |
| 纠错反馈 | `correct` | 反馈记录 | 案件编号、原预测、人工修正 |
| 模型训练 | `train` | 训练记录 | 训练编号、训练样本、训练日期 |
| 标签体系 | `schema` | 分类标签 | 标签名称、标签类别、定义说明 |
| 线索链 | `clue` | 线索记录 | 案件编号、线索编号、线索内容 |
| 处罚计算 | `penalty` | 处罚建议 | 案件编号、违法条款、建议处罚 |
| 笔录记录 | `record` | 询问笔录 | 案件编号、被询问人、询问时间 |
| 现场图 | `scene` | 现场图 | 案件编号、绘图日期、绘图人 |
| 调解记录 | `settle` | 调解记录 | 案件编号、调解日期、参与方 |
| 统计报表 | `stats` | 统计数据 | 统计日期、指标名称、指标值 |

## 约定

- 全部模块共享`frontend/src/views/WorkbenchView.vue|tsx`和一套资源路由。
- 各模块的校验和状态流转位于对应的服务文件中。
- 列表接口统一返回 `{ items, total, page, size }`，动作接口统一返回 `{ ok, message }`。
- 状态流转只允许在 `app/services` 里改，路由层不做业务判断。

## 工作台使用

分类器在本机用带标签的反馈样本构建 TF-IDF 向量，按余弦相似度寻找邻近样本。样本不足或类别分数接近时转人工复核，复核记录会进入后续预测。无需模型密钥。
