const API_BASE = '/api';
let currentUser = null;
let currentPage = 1;
let pageSize = 10;
let currentModule = 'home';
let searchKeyword = '';
let filterValue = '';

const icons = {
    'home': '🏠',
    'profile': '👤',
    'devices': '💻',
    'employees': '👥',
    'services': '🛠️',
    'software': '📱',
    'accessories': '🔧',
    'consumables': '📄',
    'users': '➕',
    'settings': '⚙️'
};

const moduleNames = {
    'home': '首页信息',
    'profile': '个人中心',
    'devices': '设备信息',
    'employees': '员工信息',
    'services': '服务资料',
    'software': '软件信息',
    'accessories': '配件信息',
    'consumables': '办公耗材',
    'users': '管理员账号',
    'settings': '系统设置'
};

const api = {
    request: async function(url, method = 'GET', data = null) {
        const options = {
            method: method,
            headers: {
                'Content-Type': 'application/json'
            },
            credentials: 'include'
        };
        if (data) {
            options.body = JSON.stringify(data);
        }
        try {
            const response = await fetch(url, options);
            const result = await response.json();
            if (response.status === 401) {
                showLogin();
                return null;
            }
            return result;
        } catch (error) {
            console.error('API Error:', error);
            showToast('网络错误，请稍后重试', 'error');
            return null;
        }
    },
    login: function(username, password) {
        return this.request(`${API_BASE}/auth/login`, 'POST', { username, password });
    },
    logout: function() {
        return this.request(`${API_BASE}/auth/logout`, 'POST');
    },
    getMenus: function() {
        return this.request(`${API_BASE}/menus`);
    },
    getList: function(module, params = {}) {
        let url = `${API_BASE}/${module}?page=${currentPage}&page_size=${pageSize}`;
        if (searchKeyword) url += `&keyword=${encodeURIComponent(searchKeyword)}`;
        if (filterValue) url += `&${params.filterKey || 'type'}=${encodeURIComponent(filterValue)}`;
        return this.request(url);
    },
    getDetail: function(module, id) {
        return this.request(`${API_BASE}/${module}/${id}`);
    },
    create: function(module, data) {
        return this.request(`${API_BASE}/${module}`, 'POST', data);
    },
    update: function(module, id, data) {
        return this.request(`${API_BASE}/${module}/${id}`, 'PUT', data);
    },
    delete: function(module, id) {
        return this.request(`${API_BASE}/${module}/${id}`, 'DELETE');
    },
    getStats: function() {
        return this.request(`${API_BASE}/dashboard/stats`);
    },
    getProfile: function() {
        return this.request(`${API_BASE}/profile`);
    },
    updateProfile: function(data) {
        return this.request(`${API_BASE}/profile`, 'PUT', data);
    },
    getSettings: function() {
        return this.request(`${API_BASE}/settings`);
    },
    updateSettings: function(data) {
        return this.request(`${API_BASE}/settings`, 'PUT', data);
    }
};

function showToast(message, type = 'success') {
    const toast = document.getElementById('toast');
    toast.textContent = message;
    toast.className = `toast ${type}`;
    toast.classList.remove('hidden');
    setTimeout(() => {
        toast.classList.add('hidden');
    }, 2500);
}

function showModal(title, bodyHtml, onConfirm, showFooter = true) {
    document.getElementById('modal-title').textContent = title;
    document.getElementById('modal-body').innerHTML = bodyHtml;
    document.getElementById('modal-overlay').classList.remove('hidden');
    
    document.getElementById('modal-footer').style.display = showFooter ? 'flex' : 'none';
    
    document.getElementById('modal-confirm').onclick = async () => {
        if (onConfirm) {
            const result = await onConfirm();
            if (result !== false) {
                hideModal();
            }
        } else {
            hideModal();
        }
    };
}

function hideModal() {
    document.getElementById('modal-overlay').classList.add('hidden');
}

function showLogin() {
    document.getElementById('login-page').classList.remove('hidden');
    document.getElementById('main-app').classList.add('hidden');
    currentUser = null;
}

function showMainApp() {
    document.getElementById('login-page').classList.add('hidden');
    document.getElementById('main-app').classList.remove('hidden');
}

async function initMenus(menus) {
    const menuContainer = document.getElementById('sidebar-menu');
    menuContainer.innerHTML = menus.map(menu => `
        <div class="menu-item" data-module="${menu.id}" data-path="${menu.path}">
            <span class="icon">${icons[menu.id] || '📋'}</span>
            <span>${menu.title}</span>
        </div>
    `).join('');
    
    menuContainer.querySelectorAll('.menu-item').forEach(item => {
        item.addEventListener('click', () => {
            const module = item.dataset.module;
            navigateTo(module);
        });
    });
}

function setActiveMenu(module) {
    document.querySelectorAll('.menu-item').forEach(item => {
        item.classList.remove('active');
        if (item.dataset.module === module) {
            item.classList.add('active');
        }
    });
    document.getElementById('page-title').textContent = moduleNames[module] || '';
}

function navigateTo(module) {
    currentModule = module;
    currentPage = 1;
    searchKeyword = '';
    filterValue = '';
    setActiveMenu(module);
    renderPage();
}

function renderPage() {
    const container = document.getElementById('page-container');
    
    switch (currentModule) {
        case 'home':
            renderHomePage();
            break;
        case 'profile':
            renderProfilePage();
            break;
        case 'devices':
            renderListPage('devices', '设备信息', {
            columns: [
                { key: 'device_code', label: '设备编号' },
                { key: 'device_name', label: '设备名称' },
                { key: 'device_type', label: '设备类型' },
                { key: 'brand', label: '品牌' },
                { key: 'model', label: '型号' },
                { key: 'purchase_date', label: '购买日期' },
                { key: 'price', label: '价格(元)' },
                { key: 'location', label: '位置' },
                { key: 'manager', label: '管理员' },
                { key: 'status', label: '状态', render: (v) => v === 'normal' ? '<span class="status-tag normal">正常</span>' : '<span class="status-tag warning">异常</span>' }
            ],
            filterKey: 'device_type',
            filterOptions: [
                { value: '', label: '全部类型' },
                { value: '教学设备', label: '教学设备' },
                { value: '办公设备', label: '办公设备' },
                { value: '网络设备', label: '网络设备' }
            ],
            formFields: [
                { key: 'device_code', label: '设备编号', type: 'text', required: true },
                { key: 'device_name', label: '设备名称', type: 'text', required: true },
                { key: 'device_type', label: '设备类型', type: 'text', required: true },
                { key: 'brand', label: '品牌', type: 'text' },
                { key: 'model', label: '型号', type: 'text' },
                { key: 'specification', label: '规格', type: 'textarea' },
                { key: 'purchase_date', label: '购买日期', type: 'date' },
                { key: 'price', label: '价格', type: 'number' },
                { key: 'location', label: '位置', type: 'text' },
                { key: 'manager', label: '管理员', type: 'text' },
                { key: 'status', label: '状态', type: 'select', options: [{value: 'normal', label: '正常'}, {value: 'warning', label: '异常'}] },
                { key: 'remark', label: '备注', type: 'textarea' }
            ]
        });
        break;
    case 'employees':
        renderListPage('employees', '员工信息', {
            columns: [
                { key: 'emp_no', label: '工号' },
                { key: 'name', label: '姓名' },
                { key: 'gender', label: '性别' },
                { key: 'department', label: '部门' },
                { key: 'position', label: '职位' },
                { key: 'education', label: '学历' },
                { key: 'phone', label: '电话' },
                { key: 'email', label: '邮箱' },
                { key: 'entry_date', label: '入职日期' },
                { key: 'status', label: '状态', render: (v) => v == 1 ? '<span class="status-tag normal">在职</span>' : '<span class="status-tag danger">离职</span>' }
            ],
            filterKey: 'department',
            filterOptions: [
                { value: '', label: '全部部门' },
                { value: '计算机学院', label: '计算机学院' },
                { value: '数学学院', label: '数学学院' },
                { value: '物理学院', label: '物理学院' },
                { value: '教务处', label: '教务处' },
                { value: '信息中心', label: '信息中心' },
                { value: '图书馆', label: '图书馆' }
            ],
            formFields: [
                { key: 'emp_no', label: '工号', type: 'text', required: true },
                { key: 'name', label: '姓名', type: 'text', required: true },
                { key: 'gender', label: '性别', type: 'select', options: [{value: '男', label: '男'}, {value: '女', label: '女'}] },
                { key: 'birthday', label: '生日', type: 'date' },
                { key: 'phone', label: '电话', type: 'text' },
                { key: 'email', label: '邮箱', type: 'email' },
                { key: 'department', label: '部门', type: 'text' },
                { key: 'position', label: '职位', type: 'text' },
                { key: 'education', label: '学历', type: 'text' },
                { key: 'entry_date', label: '入职日期', type: 'date' },
                { key: 'id_card', label: '身份证号', type: 'text' },
                { key: 'address', label: '地址', type: 'textarea' },
                { key: 'status', label: '状态', type: 'select', options: [{value: 1, label: '在职'}, {value: 0, label: '离职'}] },
                { key: 'remark', label: '备注', type: 'textarea' }
            ]
        });
        break;
    case 'services':
        renderListPage('services', '服务资料', {
            columns: [
                { key: 'service_code', label: '服务编号' },
                { key: 'service_name', label: '服务名称' },
                { key: 'service_type', label: '服务类型' },
                { key: 'provider', label: '提供方' },
                { key: 'contact_person', label: '联系人' },
                { key: 'contact_phone', label: '联系电话' },
                { key: 'service_area', label: '服务范围' },
                { key: 'fee', label: '费用(元)' },
                { key: 'status', label: '状态', render: (v) => v == 1 ? '<span class="status-tag normal">启用</span>' : '<span class="status-tag danger">禁用</span>' }
            ],
            filterKey: 'service_type',
            filterOptions: [
                { value: '', label: '全部类型' },
                { value: '网络服务', label: '网络服务' },
                { value: '教学服务', label: '教学服务' },
                { value: '办公服务', label: '办公服务' },
                { value: '维护服务', label: '维护服务' },
                { value: '软件服务', label: '软件服务' }
            ],
            formFields: [
                { key: 'service_code', label: '服务编号', type: 'text', required: true },
                { key: 'service_name', label: '服务名称', type: 'text', required: true },
                { key: 'service_type', label: '服务类型', type: 'text' },
                { key: 'description', label: '服务描述', type: 'textarea' },
                { key: 'provider', label: '提供方', type: 'text' },
                { key: 'contact_person', label: '联系人', type: 'text' },
                { key: 'contact_phone', label: '联系电话', type: 'text' },
                { key: 'service_area', label: '服务范围', type: 'text' },
                { key: 'service_hours', label: '服务时间', type: 'text' },
                { key: 'fee', label: '费用', type: 'number' },
                { key: 'status', label: '状态', type: 'select', options: [{value: 1, label: '启用'}, {value: 0, label: '禁用'}] },
                { key: 'remark', label: '备注', type: 'textarea' }
            ]
        });
        break;
    case 'software':
        renderListPage('software', '软件信息', {
            columns: [
                { key: 'software_code', label: '软件编号' },
                { key: 'software_name', label: '软件名称' },
                { key: 'software_type', label: '软件类型' },
                { key: 'version', label: '版本' },
                { key: 'developer', label: '开发商' },
                { key: 'license_type', label: '授权类型' },
                { key: 'license_count', label: '授权数量' },
                { key: 'expire_date', label: '到期日期' },
                { key: 'manager', label: '管理员' },
                { key: 'status', label: '状态', render: (v) => v == 1 ? '<span class="status-tag normal">启用</span>' : '<span class="status-tag danger">禁用</span>' }
            ],
            filterKey: 'software_type',
            filterOptions: [
                { value: '', label: '全部类型' },
                { value: '操作系统', label: '操作系统' },
                { value: '办公软件', label: '办公软件' },
                { value: '专业软件', label: '专业软件' },
                { value: '设计软件', label: '设计软件' },
                { value: '数据库软件', label: '数据库软件' },
                { value: '安全软件', label: '安全软件' }
            ],
            formFields: [
                { key: 'software_code', label: '软件编号', type: 'text', required: true },
                { key: 'software_name', label: '软件名称', type: 'text', required: true },
                { key: 'software_type', label: '软件类型', type: 'text' },
                { key: 'version', label: '版本', type: 'text' },
                { key: 'developer', label: '开发商', type: 'text' },
                { key: 'license_type', label: '授权类型', type: 'text' },
                { key: 'license_count', label: '授权数量', type: 'number' },
                { key: 'purchase_date', label: '购买日期', type: 'date' },
                { key: 'expire_date', label: '到期日期', type: 'date' },
                { key: 'price', label: '价格', type: 'number' },
                { key: 'install_path', label: '安装路径', type: 'text' },
                { key: 'manager', label: '管理员', type: 'text' },
                { key: 'status', label: '状态', type: 'select', options: [{value: 1, label: '启用'}, {value: 0, label: '禁用'}] },
                { key: 'remark', label: '备注', type: 'textarea' }
            ]
        });
        break;
    case 'accessories':
        renderListPage('accessories', '配件信息', {
            columns: [
                { key: 'accessory_code', label: '配件编号' },
                { key: 'accessory_name', label: '配件名称' },
                { key: 'accessory_type', label: '配件类型' },
                { key: 'brand', label: '品牌' },
                { key: 'model', label: '型号' },
                { key: 'unit', label: '单位' },
                { key: 'price', label: '单价(元)' },
                { key: 'stock_quantity', label: '库存数量', render: (v, row) => v <= row.min_stock ? `<span class="low-stock">${v}</span>` : v },
                { key: 'location', label: '存放位置' },
                { key: 'status', label: '状态', render: (v) => v == 1 ? '<span class="status-tag normal">正常</span>' : '<span class="status-tag danger">停用</span>' }
            ],
            filterKey: 'accessory_type',
            filterOptions: [
                { value: '', label: '全部类型' },
                { value: '电脑配件', label: '电脑配件' },
                { value: '外设配件', label: '外设配件' },
                { value: '显示设备', label: '显示设备' },
                { value: '网络配件', label: '网络配件' },
                { value: '打印耗材', label: '打印耗材' }
            ],
            formFields: [
                { key: 'accessory_code', label: '配件编号', type: 'text', required: true },
                { key: 'accessory_name', label: '配件名称', type: 'text', required: true },
                { key: 'accessory_type', label: '配件类型', type: 'text' },
                { key: 'brand', label: '品牌', type: 'text' },
                { key: 'model', label: '型号', type: 'text' },
                { key: 'specification', label: '规格', type: 'textarea' },
                { key: 'unit', label: '单位', type: 'text' },
                { key: 'price', label: '单价', type: 'number' },
                { key: 'stock_quantity', label: '库存数量', type: 'number' },
                { key: 'min_stock', label: '最低库存', type: 'number' },
                { key: 'location', label: '存放位置', type: 'text' },
                { key: 'manager', label: '管理员', type: 'text' },
                { key: 'status', label: '状态', type: 'select', options: [{value: 1, label: '正常'}, {value: 0, label: '停用'}] },
                { key: 'remark', label: '备注', type: 'textarea' }
            ]
        });
        break;
    case 'consumables':
        renderListPage('consumables', '办公耗材', {
            columns: [
                { key: 'consumable_code', label: '耗材编号' },
                { key: 'consumable_name', label: '耗材名称' },
                { key: 'consumable_type', label: '耗材类型' },
                { key: 'brand', label: '品牌' },
                { key: 'model', label: '型号' },
                { key: 'unit', label: '单位' },
                { key: 'price', label: '单价(元)' },
                { key: 'stock_quantity', label: '库存数量', render: (v, row) => v <= row.min_stock ? `<span class="low-stock">${v}</span>` : v },
                { key: 'location', label: '存放位置' },
                { key: 'manager', label: '管理员' },
                { key: 'status', label: '状态', render: (v) => v == 1 ? '<span class="status-tag normal">正常</span>' : '<span class="status-tag danger">停用</span>' }
            ],
            filterKey: 'consumable_type',
            filterOptions: [
                { value: '', label: '全部类型' },
                { value: '办公纸张', label: '办公纸张' },
                { value: '书写工具', label: '书写工具' },
                { value: '本册文具', label: '本册文具' },
                { value: '文件管理', label: '文件管理' },
                { value: '办公设备', label: '办公设备' },
                { value: '打印耗材', label: '打印耗材' }
            ],
            formFields: [
                { key: 'consumable_code', label: '耗材编号', type: 'text', required: true },
                { key: 'consumable_name', label: '耗材名称', type: 'text', required: true },
                { key: 'consumable_type', label: '耗材类型', type: 'text' },
                { key: 'brand', label: '品牌', type: 'text' },
                { key: 'model', label: '型号', type: 'text' },
                { key: 'specification', label: '规格', type: 'textarea' },
                { key: 'unit', label: '单位', type: 'text' },
                { key: 'price', label: '单价', type: 'number' },
                { key: 'stock_quantity', label: '库存数量', type: 'number' },
                { key: 'min_stock', label: '最低库存', type: 'number' },
                { key: 'location', label: '存放位置', type: 'text' },
                { key: 'manager', label: '管理员', type: 'text' },
                { key: 'status', label: '状态', type: 'select', options: [{value: 1, label: '正常'}, {value: 0, label: '停用'}] },
                { key: 'remark', label: '备注', type: 'textarea' }
            ]
        });
        break;
    case 'users':
        renderListPage('users', '管理员账号', {
            columns: [
                { key: 'username', label: '用户名' },
                { key: 'name', label: '姓名' },
                { key: 'role', label: '角色', render: (v) => v == 'admin' ? '<span class="status-tag warning">管理员</span>' : '<span class="status-tag normal">普通用户</span>' },
                { key: 'phone', label: '电话' },
                { key: 'email', label: '邮箱' },
                { key: 'department', label: '部门' },
                { key: 'status', label: '状态', render: (v) => v == 1 ? '<span class="status-tag normal">启用</span>' : '<span class="status-tag danger">禁用</span>' }
            ],
            filterKey: 'role',
            filterOptions: [
                { value: '', label: '全部角色' },
                { value: 'admin', label: '管理员' },
                { value: 'user', label: '普通用户' }
            ],
            formFields: [
                { key: 'username', label: '用户名', type: 'text', required: true },
                { key: 'password', label: '密码', type: 'password', required: true },
                { key: 'name', label: '姓名', type: 'text', required: true },
                { key: 'role', label: '角色', type: 'select', options: [{value: 'admin', label: '管理员'}, {value: 'user', label: '普通用户'}] },
                { key: 'phone', label: '电话', type: 'text' },
                { key: 'email', label: '邮箱', type: 'email' },
                { key: 'department', label: '部门', type: 'text' },
                { key: 'status', label: '状态', type: 'select', options: [{value: 1, label: '启用'}, {value: 0, label: '禁用'}] }
            ]
        });
        break;
    case 'settings':
        renderSettingsPage();
        break;
    default:
        container.innerHTML = '<div class="empty-state">页面不存在</div>';
}
}

async function renderHomePage() {
const container = document.getElementById('page-container');
const isAdmin = currentUser.role === 'admin';

let statsHtml = '';
if (isAdmin) {
    const statsResult = await api.getStats();
    if (statsResult && statsResult.code === 200) {
        const stats = statsResult.data;
        statsHtml = `
            <div class="dashboard-grid">
                <div class="stat-card">
                    <div class="stat-number">${stats.devices}</div>
                    <div class="stat-label">设备总数</div>
                </div>
                <div class="stat-card">
                    <div class="stat-number">${stats.employees}</div>
                    <div class="stat-label">员工总数</div>
                </div>
                <div class="stat-card">
                    <div class="stat-number">${stats.software}</div>
                    <div class="stat-label">软件总数</div>
                </div>
                <div class="stat-card">
                    <div class="stat-number">${stats.services}</div>
                    <div class="stat-label">服务总数</div>
                </div>
                <div class="stat-card">
                    <div class="stat-number">${stats.low_accessories}</div>
                    <div class="stat-label">库存不足配件</div>
                </div>
                <div class="stat-card">
                    <div class="stat-number">${stats.low_consumables}</div>
                    <div class="stat-label">库存不足耗材</div>
                </div>
            </div>
        `;
    }
}

const listResult = await api.getList('home-info', { filterKey: 'notice_type' });
let listHtml = '<div class="empty-state">暂无公告</div>';
if (listResult && listResult.code === 200 && listResult.data.list.length > 0) {
    listHtml = '<div class="notice-list">' + listResult.data.list.map(item => `
        <div class="notice-item" onclick="viewHomeInfo(${item.id})">
            <div class="notice-title">
                <span>
                    <span class="notice-type ${item.notice_type}">${item.notice_type === 'notice' ? '通知' : item.notice_type === 'announcement' ? '公告' : '政策'}</span>
                    ${item.title}
                </span>
            </div>
            <div class="notice-meta">
                <span>发布单位: ${item.publisher || '-'}</span>
                <span>发布日期: ${item.publish_date || '-'}</span>
            </div>
            <div class="notice-content">${item.content}</div>
        </div>
    `).join('') + '</div>';
}

let addBtn = '';
if (isAdmin) {
    addBtn = '<button class="btn btn-success" onclick="addHomeInfo()">+ 新增公告</button>';
}

container.innerHTML = `
    <div class="page-header">
        <div class="page-title">首页信息</div>
        <div>${addBtn}</div>
    </div>
    ${statsHtml}
    <div class="toolbar">
        <div class="search-box">
            <input type="text" id="search-input" placeholder="搜索公告标题..." />
            <select id="filter-select">
                <option value="">全部类型</option>
                <option value="notice">通知</option>
                <option value="announcement">公告</option>
                <option value="policy">政策</option>
            </select>
            <button class="btn btn-primary" onclick="searchList('home-info')">搜索</button>
        </div>
    </div>
    ${listHtml}
    <div id="pagination"></div>
`;

if (listResult && listResult.code === 200) {
    renderPagination(listResult.data, () => { renderHomePage();
    });
}
}

async function viewHomeInfo(id) {
const result = await api.getDetail('home-info', id);
if (result && result.code === 200) {
    const data = result.data;
    const isAdmin = currentUser.role === 'admin';
    const typeText = data.notice_type === 'notice' ? '通知' : data.notice_type === 'announcement' ? '公告' : '政策';
    showModal('公告详情', `
        <div class="detail-view">
            <div class="detail-row">
                <span class="detail-label">标题:</span>
                <span class="detail-value">${data.title}</span>
            </div>
            <div class="detail-row">
                <span class="detail-label">类型:</span>
                <span class="detail-value"><span class="notice-type ${data.notice_type}">${typeText}</span></span>
            </div>
            <div class="detail-row">
                <span class="detail-label">发布单位:</span>
                <span class="detail-value">${data.publisher || '-'}</span>
            </div>
            <div class="detail-row">
                <span class="detail-label">发布日期:</span>
                <span class="detail-value">${data.publish_date || '-'}</span>
            </div>
            <div class="detail-row">
                <span class="detail-label">内容:</span>
                <span class="detail-value" style="white-space: pre-wrap;">${data.content}</span>
            </div>
        </div>
    `, null, false);
}
}

async function addHomeInfo() {
showModal('新增公告', `
        <div class="form-group">
            <label>标题 *</label>
            <input type="text" id="form-title" required />
        </div>
        <div class="form-row">
            <div class="form-group">
                <label>类型</label>
                <select id="form-notice_type">
                    <option value="notice">通知</option>
                    <option value="announcement">公告</option>
                    <option value="policy">政策</option>
                </select>
            </div>
            <div class="form-group">
                <label>优先级</label>
                <input type="number" id="form-priority" value="0" />
            </div>
        </div>
        <div class="form-row">
            <div class="form-group">
                <label>发布单位</label>
                <input type="text" id="form-publisher" />
            </div>
            <div class="form-group">
                <label>发布日期</label>
                <input type="date" id="form-publish_date" />
            </div>
        </div>
        <div class="form-group">
            <label>内容</label>
            <textarea id="form-content" rows="6"></textarea>
        </div>
        <div class="form-group">
            <label>状态</label>
            <select id="form-status">
                <option value="1">启用</option>
                <option value="0">禁用</option>
            </select>
        </div>
    `, async () => {
        const data = {
            title: document.getElementById('form-title').value,
            notice_type: document.getElementById('form-notice_type').value,
            priority: parseInt(document.getElementById('form-priority').value),
            publisher: document.getElementById('form-publisher').value,
            publish_date: document.getElementById('form-publish_date').value,
            content: document.getElementById('form-content').value,
            status: parseInt(document.getElementById('form-status').value)
        };
        if (!data.title) {
            showToast('标题不能为空', 'error');
            return false;
        }
        const result = await api.create('home-info', data);
        if (result && result.code === 200) {
            showToast('新增成功');
            renderHomePage();
        } else if (result) {
            showToast(result.message, 'error');
            return false;
        }
    });
}

async function renderListPage(module, title, config) {
    const container = document.getElementById('page-container');
    const isAdmin = currentUser.role === 'admin';

    const result = await api.getList(module, { filterKey: config.filterKey });

    let filterHtml = '';
    if (config.filterOptions) {
        filterHtml = `<select id="filter-select">${config.filterOptions.map(opt => `<option value="${opt.value}" ${filterValue === opt.value ? 'selected' : ''}>${opt.label}</option>`).join('')}</select>`;
    }

    let addBtn = '';
    if (isAdmin) {
        addBtn = `<button class="btn btn-success" onclick="showAddForm('${module}')">+ 新增</button>`;
    }

    let tableHtml = '<div class="empty-state">暂无数据</div>';
    if (result && result.code === 200 && result.data.list.length > 0) {
        const columns = config.columns;
        tableHtml = `
            <table class="data-table">
                <thead>
                    <tr>
                        ${columns.map(col => `<th>${col.label}</th>`).join('')}
                        ${isAdmin ? '<th>操作</th>' : '<th>详情</th>'}
                    </tr>
                </thead>
                <tbody>
                    ${result.data.list.map(row => `
                        <tr>
                            ${columns.map(col => {
                                const value = row[col.key];
                                return `<td>${col.render ? col.render(value, row) : (value !== undefined && value !== null ? value : '-')}</td>`;
                            }).join('')}
                            <td>
                                <button class="action-btn" onclick="viewDetail('${module}', ${row.id})">查看</button>
                                ${isAdmin ? `
                                    <button class="action-btn" onclick="editItem('${module}', ${row.id})">编辑</button>
                                    <button class="action-btn danger" onclick="deleteItem('${module}', ${row.id})">删除</button>
                                ` : ''}
                            </td>
                        </tr>
                    `).join('')}
                </tbody>
            </table>
        `;
    }

    container.innerHTML = `
        <div class="page-header">
            <div class="page-title">${title}</div>
            <div>${addBtn}</div>
        </div>
        <div class="toolbar">
            <div class="search-box">
                <input type="text" id="search-input" placeholder="搜索..." value="${searchKeyword}" />
                ${filterHtml}
                <button class="btn btn-primary" onclick="searchList('${module}')">搜索</button>
            </div>
        </div>
        ${tableHtml}
        <div id="pagination"></div>
    `;

    if (result && result.code === 200) {
        renderPagination(result.data, () => renderListPage(module, title, config));
    }

    window.currentConfig = config;
}

function renderPagination(data, callback) {
    const pagination = document.getElementById('pagination');
    const { total, page, page_size, total_pages } = data;

    if (total_pages <= 1) {
        pagination.innerHTML = `<div class="pagination-info">共 ${total} 条记录</div>`;
        return;
    }

    let pageButtons = [];
    for (let i = 1; i <= total_pages; i++) {
        if (i === 1 || i === total_pages || (i >= page - 2 && i <= page + 2)) {
            pageButtons.push(i);
        } else if (pageButtons[pageButtons.length - 1] !== '...') {
            pageButtons.push('...');
        }
    }

    pagination.innerHTML = `
        <div class="pagination-info">共 ${total} 条记录，第 ${page}/${total_pages} 页</div>
        <button class="pagination-btn" ${page === 1 ? 'disabled' : ''} onclick="changePage(${page - 1})">上一页</button>
        ${pageButtons.map(p => p === '...'
            ? '<span>...</span>'
            : `<button class="pagination-btn ${p === page ? 'active' : ''}" onclick="changePage(${p})">${p}</button>`
        ).join('')}
        <button class="pagination-btn" ${page === total_pages ? 'disabled' : ''} onclick="changePage(${page + 1})">下一页</button>
    `;

    window.paginationCallback = callback;
}

function changePage(page) {
    currentPage = page;
    if (window.paginationCallback) {
        window.paginationCallback();
    }
}

function searchList(module) {
    searchKeyword = document.getElementById('search-input').value;
    const filterSelect = document.getElementById('filter-select');
    filterValue = filterSelect ? filterSelect.value : '';
    currentPage = 1;
    renderPage();
}

async function viewDetail(module, id) {
const result = await api.getDetail(module, id);
if (result && result.code === 200) {
    const data = result.data;
    const config = window.currentConfig;
    let html = '<div class="detail-view">';
    
    config.formFields.forEach(field => {
        const value = data[field.key];
        const displayValue = value !== undefined && value !== null && value !== '' ? value : '-';
        html += `
            <div class="detail-row">
                <span class="detail-label">${field.label}:</span>
                <span class="detail-value">${displayValue}</span>
            </div>
        `;
    });
    
    html += '</div>';
    showModal('详情', html, null, false);
}
}

function showAddForm(module) {
const config = window.currentConfig;
showModal('新增' + moduleNames[module], generateFormHtml(config.formFields), async () => {
    const data = collectFormData(config.formFields);
    if (!validateForm(config.formFields, data)) {
        return false;
    }
    const result = await api.create(module, data);
    if (result && result.code === 200) {
        showToast('新增成功');
        renderPage();
    } else if (result) {
        showToast(result.message, 'error');
        return false;
    }
});
}

async function editItem(module, id) {
const config = window.currentConfig;
const result = await api.getDetail(module, id);
if (result && result.code === 200) {
    const data = result.data;
    showModal('编辑' + moduleNames[module], generateFormHtml(config.formFields, data), async () => {
        const formData = collectFormData(config.formFields);
        if (!validateForm(config.formFields, formData)) {
            return false;
        }
        const updateResult = await api.update(module, id, formData);
        if (updateResult && updateResult.code === 200) {
            showToast('更新成功');
            renderPage();
        } else if (updateResult) {
            showToast(updateResult.message, 'error');
            return false;
        }
    });
    fillFormValues(config.formFields, data);
}
}

async function deleteItem(module, id) {
showModal('确认删除', '<p>确定要删除这条记录吗？此操作不可恢复。</p>', async () => {
    const result = await api.delete(module, id);
    if (result && result.code === 200) {
        showToast('删除成功');
        renderPage();
    } else if (result) {
        showToast(result.message, 'error');
        return false;
    }
});
}

function generateFormHtml(fields, data = null) {
let html = '';
for (let i = 0; i < fields.length; i += 2) {
    const field1 = fields[i];
    const field2 = fields[i + 1];

    if (field2) {
        html += `<div class="form-row">
            ${generateFieldHtml(field1, data)}
            ${generateFieldHtml(field2, data)}
        </div>`;
    } else {
        html += generateFieldHtml(field1, data);
    }
}
return html;
}

function generateFieldHtml(field, data) {
const value = data ? data[field.key] : '';
const id = `form-${field.key}`;
const required = field.required ? ' required' : '';

if (field.type === 'select') {
    return `<div class="form-group">
        <label>${field.label}${field.required ? ' *' : ''}</label>
        <select id="${id}"${required}>
            ${field.options.map(opt => `<option value="${opt.value}" ${value == opt.value ? 'selected' : ''}>${opt.label}</option>`).join('')}
        </select>
    </div>`;
} else if (field.type === 'textarea') {
    return `<div class="form-group">
        <label>${field.label}${field.required ? ' *' : ''}</label>
        <textarea id="${id}" rows="3"${required}>${value || ''}</textarea>
    </div>`;
} else {
    return `<div class="form-group">
        <label>${field.label}${field.required ? ' *' : ''}</label>
        <input type="${field.type}" id="${id}" value="${value || ''}"${required} />
    </div>`;
}
}

function fillFormValues(fields, data) {
fields.forEach(field => {
    const el = document.getElementById(`form-${field.key}`);
    if (el && data[field.key] !== undefined) {
        el.value = data[field.key];
    }
});
}

function collectFormData(fields) {
const data = {};
fields.forEach(field => {
    const el = document.getElementById(`form-${field.key}`);
    if (el) {
        let value = el.value;
        if (field.type === 'number') {
            value = value ? parseFloat(value) : 0;
        }
        data[field.key] = value;
    }
});
return data;
}

function validateForm(fields, data) {
for (const field of fields) {
    if (field.required && !data[field.key] && data[field.key] !== 0) {
        showToast(`${field.label}不能为空`, 'error');
        return false;
    }
}
return true;
}

async function renderProfilePage() {
const container = document.getElementById('page-container');
const result = await api.getProfile();

if (result && result.code === 200) {
    const data = result.data;
    container.innerHTML = `
        <div class="page-header">
            <div class="page-title">个人中心</div>
        </div>
        <div class="profile-section">
            <div class="form-group">
                <label>用户名</label>
                <input type="text" id="profile-username" value="${data.username}" disabled />
            </div>
            <div class="form-row">
                <div class="form-group">
                    <label>姓名 *</label>
                    <input type="text" id="profile-name" value="${data.name}" />
                </div>
                <div class="form-group">
                    <label>角色</label>
                    <input type="text" value="${data.role === 'admin' ? '管理员' : '普通用户'}" disabled />
                </div>
            </div>
            <div class="form-row">
                <div class="form-group">
                    <label>电话</label>
                    <input type="text" id="profile-phone" value="${data.phone || ''}" />
                </div>
                <div class="form-group">
                    <label>邮箱</label>
                    <input type="email" id="profile-email" value="${data.email || ''}" />
                </div>
            </div>
            <div class="form-group">
                <label>部门</label>
                <input type="text" id="profile-department" value="${data.department || ''}" />
            </div>
            <div class="form-group">
                <label>新密码 (不修改请留空</label>
                <input type="password" id="profile-password" placeholder="请输入新密码" />
            </div>
            <button class="btn btn-primary" onclick="saveProfile()">保存修改</button>
        </div>
    `;
}
}

async function saveProfile() {
const data = {
    name: document.getElementById('profile-name').value,
    phone: document.getElementById('profile-phone').value,
    email: document.getElementById('profile-email').value,
    department: document.getElementById('profile-department').value
};
const password = document.getElementById('profile-password').value;
if (password) {
    data.password = password;
}
if (!data.name) {
    showToast('姓名不能为空', 'error');
    return;
}
const result = await api.updateProfile(data);
if (result && result.code === 200) {
    showToast('保存成功');
    document.getElementById('user-name').textContent = data.name;
} else if (result) {
    showToast(result.message, 'error');
}
}

async function renderSettingsPage() {
const container = document.getElementById('page-container');
const result = await api.getSettings();

if (result && result.code === 200) {
    const settings = result.data;
    const groups = {};
    Object.values(settings).forEach(s => {
        if (!groups[s.setting_group]) groups[s.setting_group] = [];
        groups[s.setting_group].push(s);
    });

    const groupNames = {
        'basic': '基本设置',
        'display': '显示设置',
        'security': '安全设置',
        'user': '用户设置',
        'system': '系统设置'
    };

    let html = '';
    for (const [groupKey, groupSettings] of Object.entries(groups)) {
        html += `
            <div class="settings-section">
                <h3>${groupNames[groupKey] || groupKey}</h3>
                ${groupSettings.map(s => `
                    <div class="form-group">
                        <label>${s.setting_name}</label>
                        <input type="text" id="setting-${s.setting_key}" value="${s.setting_value}" />
                        <small style="color:#999;">${s.description || ''}</small>
                    </div>
                `).join('')}
            </div>
        `;
    }

    html += '<button class="btn btn-primary" onclick="saveSettings()">保存设置</button>';

    container.innerHTML = `
        <div class="page-header">
            <div class="page-title">系统设置</div>
        </div>
        ${html}
    `;

    window.currentSettings = settings;
}
}

async function saveSettings() {
const data = {};
Object.values(window.currentSettings).forEach(s => {
    const el = document.getElementById(`setting-${s.setting_key}`);
    if (el) {
        data[s.setting_key] = el.value;
    }
});
const result = await api.updateSettings(data);
if (result && result.code === 200) {
    showToast('设置保存成功');
} else if (result) {
    showToast(result.message, 'error');
}
}

document.getElementById('login-form').addEventListener('submit', async (e) => {
e.preventDefault();
const username = document.getElementById('login-username').value;
const password = document.getElementById('login-password').value;

if (!username || !password) {
    document.getElementById('login-error').textContent = '用户名和密码不能为空';
    return;
}

const result = await api.login(username, password);
if (result && result.code === 200) {
    currentUser = result.data;
    document.getElementById('user-name').textContent = currentUser.name;
    document.getElementById('user-role').textContent = currentUser.role === 'admin' ? '管理员' : '普通用户';

    const menusResult = await api.getMenus();
    if (menusResult && menusResult.code === 200) {
        initMenus(menusResult.data);
    }

    showMainApp();
    navigateTo('home');
} else if (result) {
    document.getElementById('login-error').textContent = result.message;
}
});

document.getElementById('logout-btn').addEventListener('click', async () => {
await api.logout();
showLogin();
showToast('已退出登录');
});

document.getElementById('modal-close').addEventListener('click', hideModal);
document.getElementById('modal-cancel').addEventListener('click', hideModal);
document.getElementById('modal-overlay').addEventListener('click', (e) => {
if (e.target.id === 'modal-overlay') {
    hideModal();
}
});

window.addEventListener('DOMContentLoaded', () => {
showLogin();
});
