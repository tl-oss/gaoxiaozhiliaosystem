# 高校资料管理系统

基于 Python Flask 和 MySQL 的高校资料管理系统，支持多角色权限管理、数据增删改查、搜索分页等功能。

## 功能特点

### 角色权限
- **管理员**: 拥有所有模块的管理权限（增删改查）
- **普通用户**: 仅可查看资料和维护个人信息

### 功能模块
1. **首页信息**: 公告通知管理，支持分类显示
2. **个人中心**: 用户个人信息维护、密码修改
3. **设备信息**: 教学设备、办公设备、网络设备管理
4. **员工信息**: 教职工基本信息管理
5. **服务资料**: 校园服务信息管理
6. **软件信息**: 正版软件授权管理
7. **配件信息**: 电脑配件、外设配件库存管理
8. **办公耗材**: 办公用品库存管理
9. **管理员账号**: 用户账号管理（仅管理员）
10. **系统设置**: 系统参数配置（仅管理员）

### 技术特性
- 完整的 CRUD 操作
- 关键词搜索
- 分类筛选
- 列表分页
- 库存预警提示
- 数据统计看板（仅管理员）
- 响应式界面设计

## 技术栈

- **后端**: Python 3.9+ / Flask 3.0 / PyMySQL
- **前端**: HTML5 / CSS3 / JavaScript (原生)
- **数据库**: MySQL 5.7+
- **其他**: Flask-CORS, python-dotenv

## 环境要求

- Python 3.9 或更高版本
- MySQL 5.7 或更高版本
- 浏览器：Chrome、Firefox、Edge 等现代浏览器

## 安装部署

### 1. 数据库准备

确保 MySQL 服务已启动，并创建数据库（脚本会自动创建）：

```bash
# 默认数据库配置（可在 config.py 中修改）
主机: localhost
端口: 3306
用户名: root
密码: 111111
数据库名: university_materials
```

### 2. 快速启动（推荐）

双击运行 `start.bat` 脚本，按照提示操作即可。

### 3. 手动部署

#### 步骤一：创建虚拟环境并安装依赖

```bash
# 创建虚拟环境
python -m venv venv

# 激活虚拟环境（Windows）
venv\Scripts\activate

# 安装依赖
pip install -r requirements.txt
```

#### 步骤二：初始化数据库

```bash
python database_init.py
```

#### 步骤三：启动系统

```bash
python app.py
```

## 访问系统

启动后在浏览器访问：http://localhost:5000

### 默认账号

| 角色 | 用户名 | 密码 |
|------|--------|------|
| 管理员 | admin | admin123 |
| 普通用户 | user01 | user123 |
| 普通用户 | user02 | user123 |
| 普通用户 | user03 | user123 |

## 目录结构

```
高校资料管理系统/
├── app.py                 # Flask 应用主入口
├── config.py              # 系统配置文件
├── database_init.py       # 数据库初始化脚本
├── requirements.txt       # Python 依赖包
├── .env                   # 环境变量配置
├── start.bat              # Windows 启动脚本
├── README.md              # 项目说明文档
├── venv/                  # Python 虚拟环境
└── static/                # 前端静态资源
    ├── index.html         # 主页面
    ├── css/
    │   └── style.css      # 样式文件
    └── js/
        └── app.js         # 前端逻辑脚本
```

## 数据库表结构

| 表名 | 说明 |
|------|------|
| users | 用户账号表 |
| home_info | 首页公告表 |
| devices | 设备信息表 |
| employees | 员工信息表 |
| services | 服务资料表 |
| software | 软件信息表 |
| accessories | 配件信息表 |
| consumables | 办公耗材表 |
| settings | 系统设置表 |

## 配置说明

### 修改数据库连接

编辑 `config.py` 文件：

```python
DB_HOST = 'localhost'      # 数据库地址
DB_PORT = 3306             # 端口
DB_USER = 'root'           # 用户名
DB_PASSWORD = '111111'     # 密码
DB_NAME = 'university_materials'  # 数据库名
```

### 修改系统设置

登录系统后，在"系统设置"页面可以修改：
- 站点名称
- 每页记录数
- 密码策略
- 上传限制等

## 常见问题

### 1. 无法连接数据库

- 检查 MySQL 服务是否启动
- 确认数据库密码是否正确（默认 111111）
- 检查防火墙是否拦截 3306 端口

### 2. 依赖安装失败

- 检查网络连接，可尝试使用国内镜像源
- 升级 pip：`python -m pip install --upgrade pip`

### 3. 端口被占用

修改 `app.py` 最后一行的端口号：

```python
app.run(host='0.0.0.0', port=5000, debug=True)  # 修改 5000 为其他端口
```

## 安全建议

1. 生产环境请修改 `SECRET_KEY`
2. 首次登录后及时修改默认密码
3. 生产环境关闭 `debug` 模式
4. 定期备份数据库

## 许可证

MIT License
