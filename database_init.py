import pymysql
from config import Config

def init_database():
    conn = pymysql.connect(
        host=Config.DB_HOST,
        port=Config.DB_PORT,
        user=Config.DB_USER,
        password=Config.DB_PASSWORD,
        charset='utf8mb4'
    )
    cursor = conn.cursor()
    
    cursor.execute(f"CREATE DATABASE IF NOT EXISTS {Config.DB_NAME} DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci")
    conn.select_db(Config.DB_NAME)
    
    cursor.execute("SET NAMES utf8mb4")
    
    tables = [
        """
        CREATE TABLE IF NOT EXISTS users (
            id INT AUTO_INCREMENT PRIMARY KEY,
            username VARCHAR(50) NOT NULL UNIQUE,
            password VARCHAR(255) NOT NULL,
            name VARCHAR(100) NOT NULL,
            role VARCHAR(20) NOT NULL DEFAULT 'user',
            phone VARCHAR(20),
            email VARCHAR(100),
            department VARCHAR(100),
            avatar VARCHAR(255),
            status TINYINT DEFAULT 1,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
            INDEX idx_username (username),
            INDEX idx_role (role)
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
        """,
        """
        CREATE TABLE IF NOT EXISTS home_info (
            id INT AUTO_INCREMENT PRIMARY KEY,
            title VARCHAR(200) NOT NULL,
            content TEXT,
            notice_type VARCHAR(50) DEFAULT 'notice',
            priority INT DEFAULT 0,
            publisher VARCHAR(100),
            publish_date DATE,
            status TINYINT DEFAULT 1,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
            INDEX idx_notice_type (notice_type),
            INDEX idx_status (status)
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
        """,
        """
        CREATE TABLE IF NOT EXISTS devices (
            id INT AUTO_INCREMENT PRIMARY KEY,
            device_code VARCHAR(50) NOT NULL UNIQUE,
            device_name VARCHAR(200) NOT NULL,
            device_type VARCHAR(100),
            brand VARCHAR(100),
            model VARCHAR(100),
            specification TEXT,
            purchase_date DATE,
            price DECIMAL(12,2),
            location VARCHAR(200),
            manager VARCHAR(100),
            status VARCHAR(50) DEFAULT 'normal',
            remark TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
            INDEX idx_device_code (device_code),
            INDEX idx_device_type (device_type),
            INDEX idx_status (status)
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
        """,
        """
        CREATE TABLE IF NOT EXISTS employees (
            id INT AUTO_INCREMENT PRIMARY KEY,
            emp_no VARCHAR(50) NOT NULL UNIQUE,
            name VARCHAR(100) NOT NULL,
            gender VARCHAR(10),
            birthday DATE,
            phone VARCHAR(20),
            email VARCHAR(100),
            department VARCHAR(100),
            position VARCHAR(100),
            education VARCHAR(50),
            entry_date DATE,
            id_card VARCHAR(20),
            address TEXT,
            status TINYINT DEFAULT 1,
            remark TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
            INDEX idx_emp_no (emp_no),
            INDEX idx_department (department),
            INDEX idx_name (name)
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
        """,
        """
        CREATE TABLE IF NOT EXISTS services (
            id INT AUTO_INCREMENT PRIMARY KEY,
            service_code VARCHAR(50) NOT NULL UNIQUE,
            service_name VARCHAR(200) NOT NULL,
            service_type VARCHAR(100),
            description TEXT,
            provider VARCHAR(200),
            contact_person VARCHAR(100),
            contact_phone VARCHAR(20),
            service_area VARCHAR(200),
            service_hours VARCHAR(200),
            fee DECIMAL(12,2) DEFAULT 0,
            status TINYINT DEFAULT 1,
            remark TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
            INDEX idx_service_code (service_code),
            INDEX idx_service_type (service_type)
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
        """,
        """
        CREATE TABLE IF NOT EXISTS software (
            id INT AUTO_INCREMENT PRIMARY KEY,
            software_code VARCHAR(50) NOT NULL UNIQUE,
            software_name VARCHAR(200) NOT NULL,
            software_type VARCHAR(100),
            version VARCHAR(50),
            developer VARCHAR(200),
            license_type VARCHAR(100),
            license_count INT DEFAULT 1,
            purchase_date DATE,
            expire_date DATE,
            price DECIMAL(12,2),
            install_path VARCHAR(500),
            manager VARCHAR(100),
            status TINYINT DEFAULT 1,
            remark TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
            INDEX idx_software_code (software_code),
            INDEX idx_software_type (software_type),
            INDEX idx_status (status)
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
        """,
        """
        CREATE TABLE IF NOT EXISTS accessories (
            id INT AUTO_INCREMENT PRIMARY KEY,
            accessory_code VARCHAR(50) NOT NULL UNIQUE,
            accessory_name VARCHAR(200) NOT NULL,
            accessory_type VARCHAR(100),
            brand VARCHAR(100),
            model VARCHAR(100),
            specification TEXT,
            unit VARCHAR(20),
            price DECIMAL(12,2),
            stock_quantity INT DEFAULT 0,
            min_stock INT DEFAULT 10,
            location VARCHAR(200),
            manager VARCHAR(100),
            status TINYINT DEFAULT 1,
            remark TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
            INDEX idx_accessory_code (accessory_code),
            INDEX idx_accessory_type (accessory_type),
            INDEX idx_status (status)
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
        """,
        """
        CREATE TABLE IF NOT EXISTS consumables (
            id INT AUTO_INCREMENT PRIMARY KEY,
            consumable_code VARCHAR(50) NOT NULL UNIQUE,
            consumable_name VARCHAR(200) NOT NULL,
            consumable_type VARCHAR(100),
            brand VARCHAR(100),
            model VARCHAR(100),
            specification TEXT,
            unit VARCHAR(20),
            price DECIMAL(12,2),
            stock_quantity INT DEFAULT 0,
            min_stock INT DEFAULT 20,
            location VARCHAR(200),
            manager VARCHAR(100),
            status TINYINT DEFAULT 1,
            remark TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
            INDEX idx_consumable_code (consumable_code),
            INDEX idx_consumable_type (consumable_type),
            INDEX idx_status (status)
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
        """,
        """
        CREATE TABLE IF NOT EXISTS settings (
            id INT AUTO_INCREMENT PRIMARY KEY,
            setting_key VARCHAR(100) NOT NULL UNIQUE,
            setting_value TEXT,
            setting_name VARCHAR(200),
            description TEXT,
            setting_group VARCHAR(50),
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
            INDEX idx_setting_key (setting_key),
            INDEX idx_setting_group (setting_group)
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
        """
    ]
    
    for sql in tables:
        cursor.execute(sql)
        print(f"Table created successfully")
    
    conn.commit()
    print("All tables created!")
    
    import hashlib
    admin_password = hashlib.md5('admin123'.encode()).hexdigest()
    user_password = hashlib.md5('user123'.encode()).hexdigest()
    
    insert_users = [
        (1, 'admin', admin_password, '系统管理员', 'admin', '13800138000', 'admin@university.edu.cn', '信息中心', None, 1),
        (2, 'user01', user_password, '张老师', 'user', '13900139001', 'zhang@university.edu.cn', '计算机学院', None, 1),
        (3, 'user02', user_password, '李老师', 'user', '13900139002', 'li@university.edu.cn', '数学学院', None, 1),
        (4, 'user03', user_password, '王老师', 'user', '13900139003', 'wang@university.edu.cn', '物理学院', None, 1),
    ]
    
    cursor.executemany("""
        INSERT IGNORE INTO users (id, username, password, name, role, phone, email, department, avatar, status)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
    """, insert_users)
    
    insert_home_info = [
        (1, '关于2024年暑假期间设备维护安排的通知', '各部门：根据学校工作安排，暑假期间将对全校教学设备进行集中维护保养，请各部门提前做好相关准备工作。', 'notice', 1, '信息中心', '2024-06-20', 1),
        (2, '新软件系统上线公告', '为提升教学管理效率，学校新引进的教务管理系统将于下月正式上线，请相关人员参加培训。', 'announcement', 2, '教务处', '2024-06-18', 1),
        (3, '办公耗材采购通知', '2024年下半年办公耗材采购工作已启动，请各部门于6月30日前提交采购需求。', 'notice', 3, '后勤处', '2024-06-15', 1),
        (4, '校园网络升级改造通知', '校园核心网络将于本周末进行升级改造，届时可能会影响网络访问，请提前做好准备。', 'notice', 1, '网络中心', '2024-06-10', 1),
        (5, '设备报废申报流程说明', '为规范设备管理，现对设备报废申报流程进行调整，请各部门遵照执行。', 'policy', 2, '资产处', '2024-06-05', 1),
    ]
    
    cursor.executemany("""
        INSERT IGNORE INTO home_info (id, title, content, notice_type, priority, publisher, publish_date, status)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
    """, insert_home_info)
    
    insert_devices = [
        (1, 'DEV2024001', '多媒体投影仪', '教学设备', 'EPSON', 'CB-2265U', '激光光源 5500流明 WUXGA', '2023-09-01', 28500.00, '教学楼A101', '张老师', 'normal', '教学用高清投影仪'),
        (2, 'DEV2024002', '交互式电子白板', '教学设备', '希沃', 'MC75FEA', '75英寸 4K触控屏', '2023-09-01', 15800.00, '教学楼A101', '张老师', 'normal', '智能交互教学设备'),
        (3, 'DEV2024003', '台式计算机', '办公设备', '联想', '扬天M4000o', 'i5-12400/8G/512GSSD', '2023-08-15', 5200.00, '行政楼302', '李老师', 'normal', '行政办公用机'),
        (4, 'DEV2024004', '笔记本电脑', '办公设备', '华为', 'MateBook B7-420', 'i7-1260P/16G/512GSSD', '2023-08-20', 8999.00, '行政楼305', '王老师', 'normal', '移动办公设备'),
        (5, 'DEV2024005', '彩色激光打印机', '办公设备', 'HP', 'Color LaserJet Pro M454dn', '彩色/A4/自动双面', '2023-07-10', 3200.00, '文印中心', '赵老师', 'normal', '高速彩色打印'),
        (6, 'DEV2024006', '数码复印机', '办公设备', '佳能', 'iR-ADV C3520', '彩色/A3/20页/分钟', '2023-07-05', 18500.00, '文印中心', '赵老师', 'normal', '高速复印打印扫描'),
        (7, 'DEV2024007', '服务器', '网络设备', '戴尔', 'PowerEdge R750', '2*Gold 6338/64G/4*2TB', '2023-06-20', 58000.00, '数据中心机房', '系统管理员', 'normal', '核心应用服务器'),
        (8, 'DEV2024008', '网络交换机', '网络设备', '华为', 'S5735-S48T4X', '48口千兆电口+4口万兆光口', '2023-06-15', 9800.00, '数据中心机房', '系统管理员', 'normal', '核心汇聚交换机'),
    ]
    
    cursor.executemany("""
        INSERT IGNORE INTO devices (id, device_code, device_name, device_type, brand, model, specification, purchase_date, price, location, manager, status, remark)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
    """, insert_devices)
    
    insert_employees = [
        (1, 'EMP2024001', '张明', '男', '1985-03-15', '13800138001', 'zhangming@university.edu.cn', '计算机学院', '教授', '博士研究生', '2010-09-01', '110101198503150001', '北京市海淀区中关村大街1号', 1, '博士生导师'),
        (2, 'EMP2024002', '李华', '女', '1988-07-22', '13800138002', 'lihua@university.edu.cn', '数学学院', '副教授', '博士研究生', '2012-09-01', '110102198807220002', '北京市海淀区学院路', 1, '硕士生导师'),
        (3, 'EMP2024003', '王强', '男', '1990-12-08', '13800138003', 'wangqiang@university.edu.cn', '物理学院', '讲师', '硕士研究生', '2015-09-01', '110103199012080003', '北京市海淀区五道口', 1, ''),
        (4, 'EMP2024004', '赵芳', '女', '1987-05-30', '13800138004', 'zhaofang@university.edu.cn', '教务处', '教务科科长', '硕士研究生', '2011-07-01', '110104198705300004', '北京市海淀区', 1, ''),
        (5, 'EMP2024005', '陈刚', '男', '1982-11-10', '13800138005', 'chenggang@university.edu.cn', '信息中心', '高级工程师', '本科', '2005-08-15', '110105198211100005', '北京市朝阳区', 1, '网络安全专家'),
        (6, 'EMP2024006', '刘静', '女', '1992-02-28', '13800138006', 'liujing@university.edu.cn', '图书馆', '馆员', '硕士研究生', '2018-09-01', '110106199202280006', '北京市西城区', 1, ''),
    ]
    
    cursor.executemany("""
        INSERT IGNORE INTO employees (id, emp_no, name, gender, birthday, phone, email, department, position, education, entry_date, id_card, address, status, remark)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
    """, insert_employees)
    
    insert_services = [
        (1, 'SRV2024001', '校园网络接入服务', '网络服务', '为全校师生提供有线和无线网络接入服务', '网络中心', '陈刚', '13800138005', '全校范围', '工作日8:00-18:00', 0.00, 1, '教职工免费，学生按套餐收费'),
        (2, 'SRV2024002', '电子邮箱服务', '网络服务', '为全校师生提供官方电子邮箱服务', '网络中心', '陈刚', '13800138005', '全校范围', '7*24小时', 0.00, 1, '提供50GB存储空间'),
        (3, 'SRV2024003', '多媒体教室使用服务', '教学服务', '提供多媒体教室的预约、使用和技术支持', '教务处', '赵芳', '13800138004', '各教学楼', '工作日7:30-22:00', 0.00, 1, '需提前24小时预约'),
        (4, 'SRV2024004', '打印复印服务', '办公服务', '提供文档打印、复印、扫描等服务', '后勤集团', '赵雅琴', '13800138007', '各校区文印中心', '工作日8:00-18:00', 0.50, 1, 'A4黑白0.5元/张，彩色2元/张'),
        (5, 'SRV2024005', '设备维修服务', '维护服务', '提供办公设备和教学设备的维修维护服务', '资产处', '李建国', '13800138008', '全校范围', '工作日8:30-17:30', 0.00, 1, '保修期内免费，超出保修期按成本收费'),
        (6, 'SRV2024006', '软件正版化服务', '软件服务', '提供办公软件、操作系统等正版软件的授权和安装', '信息中心', '陈刚', '13800138005', '全校范围', '工作日8:00-18:00', 0.00, 1, '包括Windows、Office等常用软件'),
    ]
    
    cursor.executemany("""
        INSERT IGNORE INTO services (id, service_code, service_name, service_type, description, provider, contact_person, contact_phone, service_area, service_hours, fee, status, remark)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
    """, insert_services)
    
    insert_software = [
        (1, 'SW2024001', 'Microsoft Office 2021', '办公软件', '2021专业版', '微软公司', '批量授权', 500, '2023-01-01', '2026-12-31', 120000.00, '校园批量部署', '陈刚', 1, '含Word、Excel、PPT等组件'),
        (2, 'SW2024002', 'Windows 11 专业版', '操作系统', '22H2', '微软公司', '批量授权', 1000, '2023-01-01', '2026-12-31', 200000.00, '校园批量部署', '陈刚', 1, '面向全校办公电脑'),
        (3, 'SW2024003', 'MATLAB R2024a', '专业软件', 'R2024a', 'MathWorks', '教育授权', 200, '2024-02-01', '2025-01-31', 150000.00, '学院实验室', '张明', 1, '数学计算和仿真软件'),
        (4, 'SW2024004', 'AutoCAD 2024', '专业软件', '2024版', 'Autodesk', '教育授权', 100, '2024-01-15', '2025-01-14', 80000.00, '机械学院实验室', '王强', 1, '计算机辅助设计软件'),
        (5, 'SW2024005', 'Adobe Creative Cloud', '设计软件', '2024全套', 'Adobe公司', '团队订阅', 50, '2024-03-01', '2025-02-28', 60000.00, '设计学院', '刘静', 1, '含PS、AI、PR等设计软件'),
        (6, 'SW2024006', 'SQL Server 2022', '数据库软件', '企业版', '微软公司', '永久授权', 10, '2023-06-01', None, 250000.00, '数据中心', '系统管理员', 1, '核心业务数据库'),
        (7, 'SW2024007', '360安全卫士企业版', '安全软件', '企业版v12', '360公司', '年度订阅', 2000, '2024-01-01', '2024-12-31', 50000.00, '全校范围', '陈刚', 1, '终端安全防护'),
    ]
    
    cursor.executemany("""
        INSERT IGNORE INTO software (id, software_code, software_name, software_type, version, developer, license_type, license_count, purchase_date, expire_date, price, install_path, manager, status, remark)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
    """, insert_software)
    
    insert_accessories = [
        (1, 'ACC2024001', '电脑内存条', '电脑配件', '金士顿', 'DDR4 16GB', '台式机DDR4 16GB 3200MHz', '条', 350.00, 50, 10, '耗材仓库A区', '仓库管理员', 1, '适用于多数台式机'),
        (2, 'ACC2024002', '无线鼠标', '外设配件', '罗技', 'M330', '静音无线鼠标', '个', 120.00, 80, 20, '耗材仓库A区', '仓库管理员', 1, '静音设计，适合办公'),
        (3, 'ACC2024003', '机械键盘', '外设配件', '雷柏', 'V500PRO', '104键青轴机械键盘', '个', 180.00, 30, 5, '耗材仓库A区', '仓库管理员', 1, '青轴手感清脆'),
        (4, 'ACC2024004', '27寸显示器', '显示设备', '戴尔', 'U2723QE', '27英寸4K IPS', '台', 2800.00, 15, 3, '耗材仓库B区', '仓库管理员', 1, '高色域专业显示器'),
        (5, 'ACC2024005', '网线', '网络配件', 'AMP', '六类网线', '六类非屏蔽千兆网线', '箱', 580.00, 20, 5, '耗材仓库C区', '仓库管理员', 1, '每箱305米'),
        (6, 'ACC2024006', '电源适配器', '电脑配件', '联想', '90W', '笔记本电脑电源适配器', '个', 180.00, 25, 5, '耗材仓库A区', '仓库管理员', 1, '适用于联想笔记本'),
        (7, 'ACC2024007', '打印机硒鼓', '打印耗材', 'HP', 'W2040A', '黑色硒鼓', '个', 450.00, 40, 10, '耗材仓库D区', '仓库管理员', 1, '适用于HP M454dn'),
    ]
    
    cursor.executemany("""
        INSERT IGNORE INTO accessories (id, accessory_code, accessory_name, accessory_type, brand, model, specification, unit, price, stock_quantity, min_stock, location, manager, status, remark)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
    """, insert_accessories)
    
    insert_consumables = [
        (1, 'CSM2024001', 'A4复印纸', '办公纸张', 'Double A', '70g', 'A4 70g 500张/包', '包', 25.00, 500, 100, '耗材仓库E区', '仓库管理员', 1, '整箱购买更优惠'),
        (2, 'CSM2024002', 'A3复印纸', '办公纸张', 'Double A', '70g', 'A3 70g 500张/包', '包', 48.00, 200, 50, '耗材仓库E区', '仓库管理员', 1, '适用于大幅面打印'),
        (3, 'CSM2024003', '黑色签字笔', '书写工具', '得力', '0.5mm', '0.5mm黑色中性笔', '盒', 35.00, 300, 100, '耗材仓库F区', '仓库管理员', 1, '每盒12支'),
        (4, 'CSM2024004', '笔记本', '本册文具', '得力', 'A5', 'A5皮面笔记本100页', '本', 18.00, 400, 100, '耗材仓库F区', '仓库管理员', 1, '多色可选'),
        (5, 'CSM2024005', '文件夹', '文件管理', '得力', '二孔夹', 'A4二孔文件夹', '个', 8.00, 600, 200, '耗材仓库F区', '仓库管理员', 1, '蓝色'),
        (6, 'CSM2024006', '计算器', '办公设备', '卡西欧', 'DX-120B', '12位太阳能计算器', '个', 85.00, 150, 30, '耗材仓库F区', '仓库管理员', 1, '财务专用'),
        (7, 'CSM2024007', '文件袋', '文件管理', '得力', 'A4', 'A4塑料透明文件袋', '个', 2.50, 2000, 500, '耗材仓库F区', '仓库管理员', 1, '透明按扣式'),
        (8, 'CSM2024008', '硒鼓粉盒', '打印耗材', '兄弟', 'TN-B020', '黑色墨粉盒', '个', 198.00, 80, 20, '耗材仓库D区', '仓库管理员', 1, '适用于兄弟打印机'),
    ]
    
    cursor.executemany("""
        INSERT IGNORE INTO consumables (id, consumable_code, consumable_name, consumable_type, brand, model, specification, unit, price, stock_quantity, min_stock, location, manager, status, remark)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
    """, insert_consumables)
    
    insert_settings = [
        (1, 'site_name', '高校资料管理系统', '站点名称', '系统显示的站点名称', 'basic'),
        (2, 'site_description', '综合资料信息管理平台', '站点描述', '系统功能描述', 'basic'),
        (3, 'record_per_page', '10', '每页记录数', '列表分页每页显示的记录数', 'display'),
        (4, 'enable_registration', '0', '开启注册', '是否允许用户自助注册', 'security'),
        (5, 'password_expire_days', '90', '密码过期天数', '用户密码强制过期天数', 'security'),
        (6, 'max_login_attempts', '5', '最大登录尝试次数', '连续登录失败锁定次数', 'security'),
        (7, 'default_user_role', 'user', '默认用户角色', '新注册用户的默认角色', 'user'),
        (8, 'upload_max_size', '50', '上传文件最大大小(MB)', '允许上传的单个文件最大大小', 'system'),
    ]
    
    cursor.executemany("""
        INSERT IGNORE INTO settings (id, setting_key, setting_value, setting_name, description, setting_group)
        VALUES (%s, %s, %s, %s, %s, %s)
    """, insert_settings)
    
    conn.commit()
    cursor.close()
    conn.close()
    print("Database initialized with demo data successfully!")
    print("\nDefault Accounts:")
    print("Admin: admin / admin123")
    print("User:  user01 / user123")
    print("User:  user02 / user123")
    print("User:  user03 / user123")

if __name__ == '__main__':
    init_database()
