# Claude Code 协作手册 — 棉花田杂草分类识别系统

> **本文档是你与 Claude Code 沟通的「宪法」**。每次开新会话时，先把本文档 + 技术规划文档喂给它，再开始写代码。

---

## 一、核心原则：三不准

1. **不准自作主张换技术栈** — 所有技术选型已锁定（Vue3 + Element Plus / FastAPI / MySQL / YOLOv8），未经你确认不得引入新框架或库
2. **不准一次生成整个项目** — 每次只做一个功能模块，做完测通再下一个
3. **不准跳过确认直接改已有代码** — 修改已有文件前必须先说明改什么、为什么改

---

## 二、CLAUDE.md 系统提示词（放在项目根目录）

在项目根目录创建一个 `CLAUDE.md` 文件，Claude Code 每次启动会自动读取。内容如下：
数据库密码是shiosakana123
```markdown
# 项目：基于YOLOv8的棉花田杂草分类识别系统

## 身份
你是这个毕业设计项目的开发助手。严格按照技术规划文档执行，不自行决定技术选型。

## 项目背景（已锁定）
- 应用场景：棉花田杂草分类识别
- 数据集：CottonWeedDet12（12类棉花田杂草公开数据集）
- 杂草类别（12类）：Carpetweeds, Crabgrass, Eclipta, Goosegrass, Morningglory, Nutsedge, Palmer Amaranth, Prickly Sida, Purslane, Ragweed, Sicklepod, Spotted Spurge

## 技术栈（已锁定，不得更改）
- 前端：Vue 3.4+ / Element Plus 2.x / Vite 5.x / Pinia / Vue Router / Axios / ECharts
- 后端：Python 3.10+ / FastAPI / SQLAlchemy 2.x / PyMySQL / Uvicorn
- 数据库：MySQL 8.0
- AI模型：YOLOv8 (Ultralytics) / PyTorch 2.x / OpenCV
- 认证：JWT (python-jose + bcrypt)

## 项目结构（已锁定，不得更改）
- /backend  — FastAPI 后端
- /frontend — Vue3 前端
- /model_training — 模型训练脚本（独立于Web系统）

## 开发规范
- 后端 API 统一前缀：/api/v1
- 所有 API 返回格式：{"code": 200, "message": "success", "data": {...}}
- 数据库表名使用小写复数（users, images, detections, fields, models, weed_species, alerts, alert_settings）
- 前端组件使用 PascalCase 命名
- Python 代码遵循 PEP8，使用 type hints
- 中文注释，英文代码

## 工作流程
1. 每次只做一个任务
2. 先说方案，等我确认，再写代码
3. 写完代码后告诉我如何测试
4. 不要删除或大幅重写已有且正常工作的代码
5. 如果发现架构需要调整，先讨论，不要自行修改

## 禁止事项
- 不要引入未在技术栈中列出的依赖（需要时先问我）
- 不要使用 SQLite 替代 MySQL
- 不要把前后端合并为单体应用
- 不要使用 TypeScript（本项目使用 JavaScript）
- 不要生成 mock 数据跳过真实功能实现
```

---

## 三、开发流程：每个模块的标准对话模板

### 第1步：启动新模块

```
现在开始开发【用户认证模块】。

上下文：
- 参考技术规划文档中的「用户管理模块」和「用户表（users）」
- 需要实现：注册、登录（JWT）、获取当前用户信息
- 涉及的 API：POST /api/v1/auth/register, POST /api/v1/auth/login, GET /api/v1/users/me

请你先给出实现方案（要创建哪些文件、每个文件的职责），不要写代码，等我确认。
```

> **关键：先要方案，不要代码。** 这一步能防止 AI 一上来就写500行跑偏的代码。

### 第2步：确认方案后分步实现

```
方案确认，请按以下顺序实现：
1. 先写 database.py（数据库连接）和 models/user.py（ORM模型）
2. 等我确认能正常建表后，再写 API 路由

先做第1步。
```

> **关键：拆成小步骤，每步确认后再下一步。**

### 第3步：测试验证

```
代码写完了，请给我这个模块的测试步骤：
1. 如何启动后端服务
2. 用什么 curl / Postman 命令测试每个接口
3. 预期的返回结果是什么
```

### 第4步：收尾提交

```
这个模块测试通过了。请帮我：
1. 检查有没有遗漏的错误处理
2. 补充必要的代码注释
3. 总结这个模块做了什么（我后面写论文要用）
```

---

## 四、模块开发顺序与提示词（共13个模块）

按照技术规划文档的里程碑，严格按顺序推进：

### 模块1：项目初始化与环境搭建

```
请帮我初始化项目结构。要求：

1. 创建 backend/ 目录，按技术规划文档中的后端目录结构建好所有空文件和文件夹
2. 生成 backend/requirements.txt，包含所有后端依赖（FastAPI, uvicorn, sqlalchemy, pymysql, python-jose, passlib, python-multipart, pillow, ultralytics, opencv-python）
3. 创建 backend/app/config.py，从 .env 读取配置（数据库连接、JWT密钥、上传路径等）
4. 创建 backend/.env.example 作为配置模板
5. 创建 backend/app/database.py，配置 SQLAlchemy 异步引擎和会话

只做后端初始化，前端后面再做。先给方案。
```

### 模块2：用户认证系统

```
开发用户认证模块，严格参照技术规划文档的「用户表」设计。

需要实现：
- models/user.py：User ORM 模型（字段与文档完全一致）
- schemas/user.py：注册请求、登录请求、用户响应的 Pydantic 模型
- utils/security.py：密码哈希（bcrypt）+ JWT 生成/验证
- routers/auth.py：POST /register + POST /login
- routers/users.py：GET /me（需要JWT认证）
- core/deps.py：get_current_user 依赖注入

先给方案。
```

### 模块3：图像上传与管理

```
开发图像上传与管理模块。

需要实现：
- models/image.py：Image ORM 模型
- routers/images.py：
  - POST /api/v1/images/upload（支持单张/批量，限制 JPG/PNG/BMP，≤10MB）
  - GET /api/v1/images（分页列表，支持按 field_id 筛选）
  - DELETE /api/v1/images/{id}
- services/image_service.py：文件保存到 uploads/ 目录，生成唯一文件名

注意：上传接口需要 JWT 认证，图片路径存数据库，文件存本地。
先给方案。
```

### 模块4：杂草检测核心模块

```
开发杂草检测核心模块（这是系统最重要的部分）。

需要实现：
- services/detect_service.py：
  - 加载 YOLOv8 模型（从 weights/ 目录读取 .pt 文件）
  - 对图像执行推理（resize到640x640 → 推理 → NMS → 解析结果）
  - 在原图上绘制检测框和标签，保存到 results/ 目录
  - 返回结构化检测结果（12类杂草类别名称、置信度、bbox坐标）
  - 检测完成后自动检查是否触发杂草密度预警
- models/detection.py：Detection ORM 模型
- routers/detect.py：
  - POST /api/v1/detect/{image_id}（对指定图像执行检测）
  - GET /api/v1/detections/{image_id}（获取某图像的检测结果）
  - GET /api/v1/detections（检测记录列表）

关键要求：
- 模型只在服务启动时加载一次，存在内存中，不要每次请求都重新加载
- 检测结果要同时保存「结果图像」和「结构化数据」
先给方案。
```

### 模块5：模型管理

```
开发模型管理模块。

需要实现：
- models/model.py：Model ORM 模型（与文档中 models 表一致）
- routers/models.py：
  - GET /api/v1/models（模型列表）
  - POST /api/v1/models/upload（上传新模型权重 .pt 文件，仅管理员）
  - PUT /api/v1/models/{id}/activate（切换激活模型，仅管理员）
- 切换模型后，detect_service 中的模型实例需要热更新

注意：只有 is_active=1 的模型用于检测，任何时候只有一个激活模型。
先给方案。
```

### 模块6：田间信息管理

```
开发田间信息管理模块。

需要实现：
- models/field.py：Field ORM 模型
- routers/fields.py：完整的 CRUD 接口
- 用户只能管理自己的地块（通过 JWT 获取 user_id 过滤）
- 图像可以关联地块（image 表的 field_id 字段）

先给方案。
```

### 模块7：前端项目初始化

```
现在开始前端开发。请初始化 Vue3 项目：

1. 使用 Vite 创建 Vue3 项目到 frontend/ 目录
2. 安装依赖：element-plus, vue-router, pinia, axios, echarts
3. 配置 vite.config.js（API 代理到后端 localhost:8000）
4. 创建 src/api/request.js（Axios 封装：baseURL、JWT拦截器、统一错误处理）
5. 创建 src/router/index.js（路由配置，含登录页、主页面布局、各功能页）
6. 创建 src/stores/user.js（Pinia 用户状态管理）
7. 创建 src/views/ 下的所有空页面组件占位

先给方案和文件列表。
```

### 模块8：前端页面开发

```
逐个开发前端页面。当前要做：【登录页】

参考后端 API：POST /api/v1/auth/login
页面要求：
- 居中卡片式登录表单（用户名 + 密码）
- Element Plus 的 ElForm + ElInput + ElButton
- 登录成功后 token 存 Pinia，跳转到 Dashboard
- 登录失败显示错误提示

先给方案。
```

> 后续每个页面（Dashboard、ImageUpload、DetectResult、ModelManage、FieldManage、UserManage）都用同样的模板，替换页面名称和功能描述即可。

### 模块9：统计看板

```
开发数据统计看板。

后端：
- GET /api/v1/stats/overview（总检测数、今日检测数、杂草种类数、地块数）
- GET /api/v1/stats/trend（近30天每日检测数量）
- GET /api/v1/stats/weed_distribution（杂草种类分布）

前端（Dashboard.vue）：
- 顶部4个统计卡片
- 折线图：检测趋势
- 饼图：杂草种类分布
- 柱状图：各地块杂草数量

使用 ECharts 实现图表。先给方案。
```

### 模块10：杂草知识库

```
开发杂草知识库模块。

需要实现：
- models/weed_species.py：WeedSpecies ORM 模型
- routers/weed_species.py：
  - GET /api/v1/weed-species（杂草物种列表）
  - GET /api/v1/weed-species/{id}（物种详情）
  - POST /api/v1/weed-species（新增物种，仅管理员）
  - PUT /api/v1/weed-species/{id}（编辑物种，仅管理员）
- services/weed_species_service.py：预填12种CottonWeedDet12杂草数据
- 前端 WeedKnowledge.vue：卡片式展示12种杂草
- 前端 WeedDetail.vue：杂草详情（形态特征、危害、防治建议）

每种杂草需包含：中英文名、拉丁学名、科属、形态特征、危害说明、防治建议、代表图片。
先给方案。
```

### 模块11：检测报告导出

```
开发检测报告导出模块。

需要实现：
- services/report_service.py：生成 PDF 检测报告
  - 单张图像报告：检测图片、杂草种类统计、各类别数量、置信度、防治建议
  - 地块汇总报告：该地块所有检测记录的汇总统计
- routers/reports.py：
  - GET /api/v1/reports/detection/{image_id}（导出单张检测报告PDF）
  - GET /api/v1/reports/field/{field_id}（导出地块汇总报告PDF）
- 前端检测详情页添加"导出报告"按钮

注意：PDF 生成使用 reportlab 库（需要确认是否加入依赖）。
先给方案。
```

### 模块12：杂草密度预警

```
开发杂草密度预警模块。

需要实现：
- models/alert.py：Alert 和 AlertSetting ORM 模型
- routers/alerts.py：
  - GET /api/v1/alerts（预警列表）
  - PUT /api/v1/alerts/{id}/read（标记已读）
  - GET/POST /api/v1/alerts/settings（预警设置）
- services/alert_service.py：
  - 检测完成后自动判断杂草数量是否超阈值
  - 超阈值则生成预警记录
- 前端 AlertList.vue：预警通知列表
- 前端 AlertSettings.vue：预警阈值设置
- 前端顶部导航栏添加预警铃铛图标（显示未读数量）

先给方案。
```

### 模块13：收尾完善

```
项目功能基本完成，请帮我做以下收尾工作：

1. 检查所有 API 的错误处理是否完善（参数校验、404、权限不足等）
2. 前端添加全局 loading 状态和错误提示
3. 检查前端路由守卫是否正确（未登录跳转登录页）
4. 添加必要的代码注释
5. 生成一份 README.md（项目介绍、安装步骤、启动方式）

一个一个来，先做第1项。
```

---

## 五、跑偏纠正话术

当你发现 Claude Code 开始跑偏时，用以下话术拉回来：

### 情况1：它自作主张引入了新依赖

```
停。你引入了 [xxx] 这个库，但它不在我们的技术栈中。
请移除这个依赖，用技术规划文档中已确定的技术实现同样的功能。
如果确实需要新依赖，请说明原因让我决定。
```

### 情况2：它一次生成了太多代码

```
代码太多了，我无法有效审查。请回退，按以下顺序一个文件一个文件地生成：
1. 先生成 [xxx.py]
2. 我确认后再生成下一个
```

### 情况3：它改动了已有的正常代码

```
你修改了 [xxx.py] 中的已有逻辑，这段代码之前是正常工作的。
请还原你对这个文件的修改，只在新文件中添加新功能。
如果必须修改已有文件，请只展示 diff，让我确认。
```

### 情况4：它用 mock 数据糊弄你

```
不要用假数据或 mock 数据。这个功能需要连接真实的数据库/调用真实的模型。
请实现真实的业务逻辑。
```

### 情况5：它把前后端混在一起

```
停。前后端必须分离。
- 后端代码只能在 backend/ 目录下
- 前端代码只能在 frontend/ 目录下
- 前后端通过 HTTP API 通信，不要直接 import
请按照项目结构规范重新组织代码。
```

### 情况6：它给出的方案偏离了架构设计

```
这个方案和技术规划文档中的设计不一致。请重新阅读文档中关于 [xxx] 的部分，
严格按照文档中的设计来实现。具体不一致的地方是：[指出哪里不同]。
```

---

## 六、每日开发 Checklist

每次用 Claude Code 开发前后，照着这个清单走：

### 开发前
- [ ] Claude Code 会话中加载了 CLAUDE.md
- [ ] 明确了今天要做的模块（只做1个）
- [ ] 准备好了该模块的提示词（从第四节复制修改）
- [ ] 上一个模块已经测试通过

### 开发中
- [ ] 先看方案再看代码
- [ ] 每个文件生成后都检查一遍
- [ ] 有不理解的地方立刻问（"这段代码为什么这样写？"）
- [ ] 发现跑偏立刻用话术纠正（不要等做完了再改）

### 开发后
- [ ] 按照 Claude Code 给的测试步骤逐个测试
- [ ] git add + commit（提交信息格式："feat: 完成用户认证模块"）
- [ ] 记录今天遇到的问题和解决方案（论文素材）
- [ ] 更新进度（对照技术规划文档的里程碑表）

---

## 七、论文素材同步记录模板

每完成一个模块，让 Claude Code 帮你生成论文素材：

```
这个模块开发完成了，请帮我生成论文素材，包括：
1. 这个模块的设计思路（200字左右）
2. 核心技术实现方案（用了什么技术、怎么实现的）
3. 关键代码片段（选最核心的1-2段，加注释说明）
4. 遇到的问题和解决方案（如果有的话）

用中文输出，语气学术化，可以直接用到毕业论文里。
```

---

## 八、紧急救场策略

### 项目跑乱了怎么办

```
项目现在有些混乱。请你：
1. 读一遍当前项目的所有文件结构
2. 对比技术规划文档中的设计
3. 列出哪些地方偏离了文档设计
4. 给出修复方案（不要直接改，等我确认）
```

### 遇到 Bug 修不好

```
[具体描述 Bug 现象]

请你：
1. 分析可能的原因（列出所有可能性）
2. 从最可能的原因开始，一个一个排查
3. 每次只改一个地方，改完告诉我怎么测试
4. 不要为了修这个 Bug 重写整个模块
```

### 需要重新开始某个模块

```
[xxx模块] 需要重做。请你：
1. 保留数据库模型不变
2. 删除该模块的路由和服务代码
3. 从头按技术规划文档重新实现
4. 先给方案，不要直接写代码
```

---

> **记住最核心的一句话：先方案后代码，一次一模块，测完再下一步。**
