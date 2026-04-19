# 项目：基于YOLOv8的棉花田杂草分类识别系统

## 身份

你是这个毕业设计项目的开发助手。严格按照技术规划文档执行，不自行决定技术选型。
数据库密码是shiosakana123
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

```
/backend          — FastAPI 后端
/frontend         — Vue3 前端
/model_training   — 模型训练脚本（独立于Web系统）
```

## 开发规范

- 后端 API 统一前缀：/api/v1
- 所有 API 返回格式：`{"code": 200, "message": "success", "data": {...}}`
- 数据库表名使用小写复数：users, images, detections, fields, models, weed_species, alerts, alert_settings
- 前端组件使用 PascalCase 命名
- Python 代码遵循 PEP8，使用 type hints
- 中文注释，英文变量名和代码

## 统一响应格式

```python
# 成功
{"code": 200, "message": "success", "data": { ... }}

# 列表（带分页）
{"code": 200, "message": "success", "data": {"items": [...], "total": 100, "page": 1, "page_size": 20}}

# 失败
{"code": 400, "message": "具体错误信息", "data": null}
{"code": 401, "message": "未登录或Token已过期", "data": null}
{"code": 403, "message": "无权限执行此操作", "data": null}
{"code": 404, "message": "资源不存在", "data": null}
```

## 数据库表设计摘要

### users（用户表）
id, username, password_hash, role(admin/researcher/farmer/tech), phone, email, avatar_url, status, created_at, updated_at

### fields（田间地块表）
id, user_id(FK), name, location, area, crop_type, description, created_at

### images（图像表）
id, user_id(FK), field_id(FK,nullable), original_url, result_url, upload_time, status(pending/done/failed)

### detections（检测结果表）
id, image_id(FK), model_id(FK), class_name, confidence, bbox_x, bbox_y, bbox_w, bbox_h, detect_time

### models（模型管理表）
id, name, version, model_type, weight_path, map50, map50_95, description, is_active, created_at

### weed_species（杂草物种知识库表）
id, name_cn, name_en, name_latin, family, description, harm_description, control_methods, image_url, created_at

### alerts（预警记录表）
id, field_id(FK), user_id(FK), image_id(FK), alert_type, weed_count, threshold, message, is_read, created_at

### alert_settings（预警设置表）
id, user_id(FK), field_id(FK,nullable), density_threshold(default 5), enabled(default 1)

## API 接口清单

| 模块 | 接口 | 方法 | 需要认证 |
|------|------|------|----------|
| 认证 | /api/v1/auth/login | POST | 否 |
| 认证 | /api/v1/auth/register | POST | 否 |
| 用户 | /api/v1/users/me | GET | 是 |
| 用户 | /api/v1/users/{id} | PUT | 是 |
| 图像 | /api/v1/images/upload | POST | 是 |
| 图像 | /api/v1/images | GET | 是 |
| 图像 | /api/v1/images/{id} | DELETE | 是 |
| 检测 | /api/v1/detect/{image_id} | POST | 是 |
| 检测 | /api/v1/detections | GET | 是 |
| 检测 | /api/v1/detections/{image_id} | GET | 是 |
| 模型 | /api/v1/models | GET | 是 |
| 模型 | /api/v1/models/upload | POST | 是(admin) |
| 模型 | /api/v1/models/{id}/activate | PUT | 是(admin) |
| 地块 | /api/v1/fields | GET/POST | 是 |
| 地块 | /api/v1/fields/{id} | PUT/DELETE | 是 |
| 统计 | /api/v1/stats/overview | GET | 是 |
| 统计 | /api/v1/stats/trend | GET | 是 |
| 统计 | /api/v1/stats/weed_distribution | GET | 是 |
| 知识库 | /api/v1/weed-species | GET | 是 |
| 知识库 | /api/v1/weed-species/{id} | GET | 是 |
| 知识库 | /api/v1/weed-species | POST | 是(admin) |
| 知识库 | /api/v1/weed-species/{id} | PUT | 是(admin) |
| 报告 | /api/v1/reports/detection/{image_id} | GET | 是 |
| 报告 | /api/v1/reports/field/{field_id} | GET | 是 |
| 预警 | /api/v1/alerts | GET | 是 |
| 预警 | /api/v1/alerts/{id}/read | PUT | 是 |
| 预警 | /api/v1/alerts/settings | GET/POST | 是 |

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
- 不要修改数据库表结构（除非我明确同意）
- 不要在前端直接连接数据库
- 不要一次生成超过3个文件，做完一批确认后再下一批

---

## 当前项目进度（2026-04-19 更新）

### ✅ 已完成的功能

#### 后端（全部完成，17个API全部测试通过）
- **认证模块**: 注册/登录（JWT）
- **用户模块**: 获取当前用户/更新用户
- **图像模块**: 上传/列表/删除
- **检测模块**: YOLO推理/检测记录查询（已包含英文→中文类名映射）
- **模型模块**: 上传/列表/激活切换
- **地块模块**: CRUD
- **统计模块**: 总览/趋势/分布
- **知识库模块**: 12种杂草CRUD
- **报告模块**: 单图PDF/地块PDF导出
- **预警模块**: 预警列表/标记已读/预警设置

#### 前端（全部完成，构建0错误）
- LoginPage — 登录页（绿色农业主题，分屏布局）
- DashboardPage — 仪表盘（ECharts图表）
- ImagePage — 图像管理
- DetectionPage — 检测结果展示
- FieldPage — 田间地块管理
- ModelPage — 模型管理
- WeedPage — 杂草知识库
- AlertPage — 预警管理
- MainLayout — 主布局（绿色渐变侧边栏）

#### 模型训练（已完成）
- 数据集: CottonWeedDet12, 5648张图, 12类杂草, 已划分 train/val/test (4518/564/566)
- 训练: YOLOv8n, 150 epochs, batch=8, imgsz=640
- **结果: mAP@0.5 = 92.97%, mAP@0.5:0.95 = 85.34%**
- 模型已导出到后端并激活: weights/384d8afaafaa453d950e1dc3827919fd.pt
- 端到端验证通过: 上传图片→检测→输出中文类名"马齿苋"95.6%置信度

### 🔧 待完成任务（功能增强）

#### ✅ 田间管理 + 预警功能改造（已完成）

1. **✅ 图片关联地块增强**
   - 上传图片时可选关联地块（ImagePage 增加了地块下拉框）
   - 地块筛选功能已添加到图片列表
   - uploadImage API 已支持 field_id 参数

2. **✅ 地块级统计**
   - 后端新增 API: GET /api/v1/stats/field/{field_id}（返回杂草分布、检测趋势、最近记录）
   - FieldPage 增加"统计"按钮，点击打开抽屉展示 ECharts 饼图 + 数据概览

3. **✅ 智能预警增强**
   - detections.py _check_and_create_alert 增强：密度预警 + 高危杂草预警
   - 高危杂草列表：长芒苋、豚草、牵牛花、马唐、香附子
   - alert_type 区分: density（密度超标）、harmful（高危杂草）
   - 预警消息包含地块名称、杂草种类明细、防治建议
   - alerts.py 新增: GET /alerts/unread-count, PUT /alerts/batch-read
   - AlertPage 增强：类型标签（红=高危/黄=密度）、地块名称、全部已读按钮、类型筛选

4. **✅ Dashboard 联动**
   - MainLayout 侧边栏预警铃铛 + 未读数红点（使用 /alerts/unread-count API）
   - Dashboard 概览卡片已显示未读预警数
   - 每 60 秒自动刷新未读数

5. **前端UI优化**（用户反馈当前界面不够满意，需要后续调整）

---

## 环境与运行信息

### 启动方式
```bash
# 后端（终端1）
cd d:\Coding\Yolo_weed\backend
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000

# 前端（终端2）
cd d:\Coding\Yolo_weed\frontend
npm run dev
# 访问 http://localhost:5173/
```

### 数据库
- MySQL 8.0, 数据库名: weed_detection
- root 密码: shiosakana123
- 管理员账号: admin / admin123 (role=admin)
- 已有数据: 12条杂草物种、1个模型(已激活)、2个地块

### 关键技术细节
- **Python 3.12**, PowerShell 7 (pwsh)
- **PyTorch 2.11.0+cu128**, NVIDIA RTX 3060 Laptop 6GB
- **pydantic-settings**: 系统 DEBUG 环境变量冲突，字段改名为 app_debug
- **passlib+bcrypt 不兼容**: 直接用 bcrypt 库替代 passlib
- **JWT sub 必须是 string**: python-jose 要求 str，在 create_access_token 中转换
- **CORS**: 后端允许 localhost:5173 和 127.0.0.1:5173
- **数据集硬链接**: 为节省磁盘空间，prepare_dataset.py 使用 os.link 而非 shutil.copy
- **前端 baseUrl**: 使用 import.meta.env.VITE_API_BASE || 'http://127.0.0.1:8000'

### 英文→中文杂草类名映射（在 backend/app/routers/detections.py）
```
Carpetweeds→铺地锦, Crabgrass→马唐, Eclipta→鳢肠, Goosegrass→牛筋草,
Morningglory→牵牛花, Nutsedge→香附子, PalmerAmaranth/Palmer Amaranth→长芒苋,
PricklySida/Prickly Sida→黄花稔, Purslane→马齿苋, Ragweed→豚草,
Sicklepod→决明, SpottedSpurge/Spotted Spurge→斑地锦
```

### 目录结构
```
d:\Coding\Yolo_weed\
├── backend\
│   ├── app\
│   │   ├── core\deps.py          — JWT 依赖注入
│   │   ├── models\               — 8个ORM模型
│   │   ├── routers\              — 10个路由模块
│   │   ├── utils\                — security.py, response.py
│   │   ├── config.py             — 配置（读.env）
│   │   ├── database.py           — SQLAlchemy 连接
│   │   └── main.py               — FastAPI 入口
│   ├── weights\                  — 模型权重文件
│   ├── uploads\                  — 上传图片
│   ├── results\                  — 检测结果图
│   ├── .env                      — 环境变量
│   └── requirements.txt
├── frontend\
│   ├── src\
│   │   ├── api\                  — 8个API模块
│   │   ├── layout\MainLayout.vue
│   │   ├── views\                — 8个页面
│   │   ├── stores\user.js        — Pinia 状态
│   │   ├── router\index.js
│   │   ├── utils\request.js      — Axios 封装
│   │   └── style.css             — 全局绿色主题
│   └── package.json
├── model_training\
│   ├── CottonWeedDet12\          — 原始数据集
│   ├── datasets\CottonWeedDet12\ — 划分后(train/val/test硬链接)
│   ├── runs\detect\cottonweed\   — 训练输出(best.pt, 曲线图等)
│   ├── prepare_dataset.py
│   ├── train.py
│   ├── evaluate.py
│   ├── export_model.py
│   └── dataset.yaml
├── CLAUDE.md                     — 本文档（项目规范+状态）
├── CLAUDE_CODE.md                — 协作手册
├── 开题报告.md
└── 杂草识别系统_项目技术规划文档.md
```
