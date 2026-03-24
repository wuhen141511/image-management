# 图片管理系统设计文档

## 概述

一个面向团队局域网使用的二维码图片管理系统，支持图片上传、管理、Tag 标记、属性记录和关联关系管理。

## 技术栈

| 层级 | 技术 |
|------|------|
| 后端 | FastAPI (Python) |
| 前端 | Vue3 + Tailwind CSS + Vite |
| 数据库 | PostgreSQL |
| 文件存储 | 本地文件系统 |
| 认证 | JWT Token |

## 数据模型

### Image 表
| 字段 | 类型 | 说明 |
|------|------|------|
| id | UUID | 主键 |
| qr_content | VARCHAR | 二维码内容（索引） |
| image_type | ENUM | 'registration' / 'verification' |
| file_path | VARCHAR | 存储路径 |
| thumbnail_path | VARCHAR | 缩略图路径 |
| created_at | TIMESTAMP | 创建时间 |
| created_by | FK -> User | 上传者 |
| registration_image_id | FK -> Image | 关联注册图（仅核验图） |

### ImageAttribute 表（通用属性）
| 字段 | 类型 | 说明 |
|------|------|------|
| id | UUID | 主键 |
| image_id | FK -> Image | 所属图片 |
| key | VARCHAR | 属性键 |
| value | VARCHAR | 属性值 |

### Tag 表
| 字段 | 类型 | 说明 |
|------|------|------|
| id | UUID | 主键 |
| name | VARCHAR | 标签名（唯一） |

### ImageTag 表（多对多）
| 字段 | 类型 | 说明 |
|------|------|------|
| image_id | FK -> Image | 所属图片 |
| tag_id | FK -> Tag | 所属标签 |

### User / Role 表
| 字段 | 类型 | 说明 |
|------|------|------|
| id | UUID | 主键 |
| username | VARCHAR | 用户名（唯一） |
| password_hash | VARCHAR | 密码哈希 |
| role | FK -> Role | 角色 |

### Role 枚举
- `admin`: 管理员（全部权限）
- `editor`: 编辑（上传/编辑/删除）
- `uploader`: 上传者（只能上传）
- `viewer`: 查看者（只读）

## 核心业务规则

### 注册图规则
- 二维码内容唯一：同一二维码内容只允许一张注册图

### 核验图规则
- 二维码内容可重复
- 上传时必须指定关联的注册图
- 关联方式：手动指定 或 按二维码内容自动匹配
- 自动匹配失败时上传失败

## API 设计

### 认证
| 方法 | 路径 | 说明 |
|------|------|------|
| POST | `/api/auth/login` | 登录，返回 JWT Token |

### 图片管理
| 方法 | 路径 | 说明 | 权限 |
|------|------|------|------|
| GET | `/api/images` | 列表/筛选/搜索 | viewer+ |
| POST | `/api/images` | 上传图片 | uploader+ |
| GET | `/api/images/{id}` | 详情 | viewer+ |
| PUT | `/api/images/{id}` | 更新属性/Tags | editor+ |
| DELETE | `/api/images/{id}` | 删除 | editor+ |
| GET | `/api/images/{id}/related` | 获取关联图片 | viewer+ |

### 标签管理
| 方法 | 路径 | 说明 | 权限 |
|------|------|------|------|
| GET | `/api/tags` | 列表 | viewer+ |
| POST | `/api/tags` | 创建 | editor+ |
| PUT | `/api/tags/{id}` | 更新 | editor+ |
| DELETE | `/api/tags/{id}` | 删除 | editor+ |

### 属性键管理
| 方法 | 路径 | 说明 | 权限 |
|------|------|------|------|
| GET | `/api/attributes/keys` | 获取可用属性键列表 | viewer+ |
| POST | `/api/attributes/keys` | 创建属性键 | editor+ |
| DELETE | `/api/attributes/keys/{id}` | 删除属性键 | editor+ |

### 用户管理
| 方法 | 路径 | 说明 | 权限 |
|------|------|------|------|
| GET | `/api/users` | 用户列表 | admin |
| POST | `/api/users` | 创建用户 | admin |
| PUT | `/api/users/{id}` | 更新用户 | admin |
| DELETE | `/api/users/{id}` | 删除用户 | admin |

## 前端页面

| 路径 | 说明 |
|------|------|
| `/` | 主页：网格视图 + 筛选栏 |
| `/images/:id` | 详情页：大图 + 侧边信息面板 |
| `/login` | 登录页 |
| `/admin/tags` | 标签管理（admin） |
| `/admin/users` | 用户管理（admin） |

## MVP 范围

### 完成
- 用户认证（JWT）
- 角色权限控制
- 图片上传（含二维码解析）
- 自动关联注册图/核验图
- 通用属性管理
- 动态 Tag 管理
- 网格视图 + 筛选（类型/Tag/二维码内容/属性/上传者/日期）
- 图片详情页 + 关联关系展示

### 后续扩展
- 图片批量操作
- 高级搜索（正则匹配等）
- 缩略图自定义尺寸
- 操作日志审计
- 图片处理流水线集成
