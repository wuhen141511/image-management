# 图片管理系统

一个面向团队使用的二维码图片管理系统，支持图片上传、管理、Tag 标记和关联关系管理。

## 技术栈

- 后端: FastAPI + PostgreSQL
- 前端: Vue3 + Tailwind CSS + Vite
- 认证: JWT Token

## 快速开始

### 后端

```bash
cd backend
pip install -r requirements.txt
python init_db.py  # 初始化数据库
uvicorn main:app --reload
```

### 前端

```bash
cd frontend
npm install
npm run dev
```

## 默认账号

- 用户名: admin
- 密码: admin123
