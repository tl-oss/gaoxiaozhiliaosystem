from flask import Flask, request, jsonify, session, send_from_directory
from flask_cors import CORS
import pymysql
import hashlib
import os
from functools import wraps
from config import Config
from datetime import datetime, date

app = Flask(__name__, static_folder='static', static_url_path='')
app.secret_key = Config.SECRET_KEY
CORS(app, supports_credentials=True)

def get_db_connection():
    conn = pymysql.connect(
        host=Config.DB_HOST,
        port=Config.DB_PORT,
        user=Config.DB_USER,
        password=Config.DB_PASSWORD,
        database=Config.DB_NAME,
        charset='utf8mb4',
        cursorclass=pymysql.cursors.DictCursor
    )
    return conn

def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            return jsonify({'code': 401, 'message': '未登录或登录已过期'}), 401
        return f(*args, **kwargs)
    return decorated_function

def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            return jsonify({'code': 401, 'message': '未登录或登录已过期'}), 401
        if session.get('user_role') != 'admin':
            return jsonify({'code': 403, 'message': '权限不足，需要管理员权限'}), 403
        return f(*args, **kwargs)
    return decorated_function

def serialize_row(row):
    if row is None:
        return None
    result = {}
    for key, value in row.items():
        if isinstance(value, (datetime, date)):
            result[key] = value.strftime('%Y-%m-%d %H:%M:%S') if isinstance(value, datetime) else value.strftime('%Y-%m-%d')
        else:
            result[key] = value
    return result

def serialize_rows(rows):
    return [serialize_row(row) for row in rows]

def get_paginated_list(table_name, columns, search_columns=None, page=1, page_size=10, search_keyword=None, extra_where=None, order_by=None):
    conn = get_db_connection()
    cursor = conn.cursor()
    
    offset = (page - 1) * page_size
    column_str = ', '.join(columns)
    where_clauses = []
    params = []
    
    if search_keyword and search_columns:
        search_conditions = ' OR '.join([f"{col} LIKE %s" for col in search_columns])
        where_clauses.append(f"({search_conditions})")
        params.extend([f"%{search_keyword}%"] * len(search_columns))
    
    if extra_where:
        where_clauses.append(extra_where[0])
        params.extend(extra_where[1] if len(extra_where) > 1 else [])
    
    where_sql = f"WHERE {' AND '.join(where_clauses)}" if where_clauses else ""
    order_sql = f"ORDER BY {order_by}" if order_by else "ORDER BY id DESC"
    
    count_sql = f"SELECT COUNT(*) as total FROM {table_name} {where_sql}"
    cursor.execute(count_sql, params)
    total = cursor.fetchone()['total']
    
    data_sql = f"SELECT {column_str} FROM {table_name} {where_sql} {order_sql} LIMIT %s OFFSET %s"
    cursor.execute(data_sql, params + [page_size, offset])
    data = cursor.fetchall()
    
    cursor.close()
    conn.close()
    
    return {
        'total': total,
        'page': page,
        'page_size': page_size,
        'total_pages': (total + page_size - 1) // page_size,
        'list': serialize_rows(data)
    }

def execute_insert(table_name, data):
    conn = get_db_connection()
    cursor = conn.cursor()
    
    columns = ', '.join(data.keys())
    placeholders = ', '.join(['%s'] * len(data))
    values = list(data.values())
    
    sql = f"INSERT INTO {table_name} ({columns}) VALUES ({placeholders})"
    cursor.execute(sql, values)
    conn.commit()
    
    insert_id = cursor.lastrowid
    cursor.close()
    conn.close()
    return insert_id

def execute_update(table_name, data, id_value, id_column='id'):
    conn = get_db_connection()
    cursor = conn.cursor()
    
    set_clauses = ', '.join([f"{key} = %s" for key in data.keys()])
    values = list(data.values()) + [id_value]
    
    sql = f"UPDATE {table_name} SET {set_clauses} WHERE {id_column} = %s"
    cursor.execute(sql, values)
    conn.commit()
    
    affected = cursor.rowcount
    cursor.close()
    conn.close()
    return affected

def execute_delete(table_name, id_value, id_column='id'):
    conn = get_db_connection()
    cursor = conn.cursor()
    
    sql = f"DELETE FROM {table_name} WHERE {id_column} = %s"
    cursor.execute(sql, [id_value])
    conn.commit()
    
    affected = cursor.rowcount
    cursor.close()
    conn.close()
    return affected

def execute_select_one(table_name, columns, id_value, id_column='id'):
    conn = get_db_connection()
    cursor = conn.cursor()
    
    column_str = ', '.join(columns)
    sql = f"SELECT {column_str} FROM {table_name} WHERE {id_column} = %s"
    cursor.execute(sql, [id_value])
    row = cursor.fetchone()
    
    cursor.close()
    conn.close()
    return serialize_row(row)

@app.route('/')
def index():
    return send_from_directory('static', 'index.html')

@app.route('/api/auth/login', methods=['POST'])
def login():
    data = request.get_json()
    username = data.get('username', '').strip()
    password = data.get('password', '').strip()
    
    if not username or not password:
        return jsonify({'code': 400, 'message': '用户名和密码不能为空'})
    
    password_md5 = hashlib.md5(password.encode()).hexdigest()
    
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM users WHERE username = %s AND status = 1", [username])
    user = cursor.fetchone()
    cursor.close()
    conn.close()
    
    if not user:
        return jsonify({'code': 401, 'message': '用户名或密码错误'})
    
    if user['password'] != password_md5:
        return jsonify({'code': 401, 'message': '用户名或密码错误'})
    
    session['user_id'] = user['id']
    session['username'] = user['username']
    session['user_name'] = user['name']
    session['user_role'] = user['role']
    
    user_data = serialize_row(user)
    user_data.pop('password', None)
    
    return jsonify({'code': 200, 'message': '登录成功', 'data': user_data})

@app.route('/api/auth/logout', methods=['POST'])
def logout():
    session.clear()
    return jsonify({'code': 200, 'message': '退出成功'})

@app.route('/api/auth/info', methods=['GET'])
@login_required
def get_user_info():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM users WHERE id = %s", [session['user_id']])
    user = cursor.fetchone()
    cursor.close()
    conn.close()
    
    user_data = serialize_row(user)
    user_data.pop('password', None)
    
    return jsonify({'code': 200, 'data': user_data})

@app.route('/api/dashboard/stats', methods=['GET'])
@login_required
def get_dashboard_stats():
    conn = get_db_connection()
    cursor = conn.cursor()
    
    stats = {}
    cursor.execute("SELECT COUNT(*) as count FROM devices WHERE status = 'normal'")
    stats['devices'] = cursor.fetchone()['count']
    
    cursor.execute("SELECT COUNT(*) as count FROM employees WHERE status = 1")
    stats['employees'] = cursor.fetchone()['count']
    
    cursor.execute("SELECT COUNT(*) as count FROM software WHERE status = 1")
    stats['software'] = cursor.fetchone()['count']
    
    cursor.execute("SELECT COUNT(*) as count FROM services WHERE status = 1")
    stats['services'] = cursor.fetchone()['count']
    
    cursor.execute("SELECT COUNT(*) as count FROM accessories WHERE stock_quantity <= min_stock")
    stats['low_accessories'] = cursor.fetchone()['count']
    
    cursor.execute("SELECT COUNT(*) as count FROM consumables WHERE stock_quantity <= min_stock")
    stats['low_consumables'] = cursor.fetchone()['count']
    
    cursor.close()
    conn.close()
    
    return jsonify({'code': 200, 'data': stats})

@app.route('/api/home-info', methods=['GET'])
@login_required
def get_home_info_list():
    page = int(request.args.get('page', 1))
    page_size = int(request.args.get('page_size', 10))
    keyword = request.args.get('keyword', '')
    notice_type = request.args.get('notice_type', '')
    
    search_columns = ['title', 'content', 'publisher']
    extra_where = None
    if notice_type:
        extra_where = ("notice_type = %s", [notice_type])
    
    columns = ['id', 'title', 'content', 'notice_type', 'priority', 'publisher', 'publish_date', 'status', 'created_at']
    result = get_paginated_list('home_info', columns, search_columns, page, page_size, keyword, extra_where, 'priority DESC, created_at DESC')
    return jsonify({'code': 200, 'data': result})

@app.route('/api/home-info/<int:id>', methods=['GET'])
@login_required
def get_home_info(id):
    columns = ['id', 'title', 'content', 'notice_type', 'priority', 'publisher', 'publish_date', 'status', 'created_at', 'updated_at']
    data = execute_select_one('home_info', columns, id)
    return jsonify({'code': 200, 'data': data})

@app.route('/api/home-info', methods=['POST'])
@admin_required
def create_home_info():
    data = request.get_json()
    insert_data = {
        'title': data.get('title', ''),
        'content': data.get('content', ''),
        'notice_type': data.get('notice_type', 'notice'),
        'priority': data.get('priority', 0),
        'publisher': data.get('publisher', ''),
        'publish_date': data.get('publish_date', datetime.now().strftime('%Y-%m-%d')),
        'status': data.get('status', 1)
    }
    new_id = execute_insert('home_info', insert_data)
    return jsonify({'code': 200, 'message': '创建成功', 'data': {'id': new_id}})

@app.route('/api/home-info/<int:id>', methods=['PUT'])
@admin_required
def update_home_info(id):
    data = request.get_json()
    update_data = {}
    for key in ['title', 'content', 'notice_type', 'priority', 'publisher', 'publish_date', 'status']:
        if key in data:
            update_data[key] = data[key]
    execute_update('home_info', update_data, id)
    return jsonify({'code': 200, 'message': '更新成功'})

@app.route('/api/home-info/<int:id>', methods=['DELETE'])
@admin_required
def delete_home_info(id):
    execute_delete('home_info', id)
    return jsonify({'code': 200, 'message': '删除成功'})

@app.route('/api/devices', methods=['GET'])
@login_required
def get_devices_list():
    page = int(request.args.get('page', 1))
    page_size = int(request.args.get('page_size', 10))
    keyword = request.args.get('keyword', '')
    device_type = request.args.get('device_type', '')
    status = request.args.get('status', '')
    
    search_columns = ['device_code', 'device_name', 'brand', 'model', 'location', 'manager']
    extra_where = None
    where_parts = []
    where_params = []
    if device_type:
        where_parts.append("device_type = %s")
        where_params.append(device_type)
    if status:
        where_parts.append("status = %s")
        where_params.append(status)
    if where_parts:
        extra_where = (' AND '.join(where_parts), where_params)
    
    columns = ['id', 'device_code', 'device_name', 'device_type', 'brand', 'model', 'specification', 'purchase_date', 'price', 'location', 'manager', 'status', 'remark', 'created_at']
    result = get_paginated_list('devices', columns, search_columns, page, page_size, keyword, extra_where)
    return jsonify({'code': 200, 'data': result})

@app.route('/api/devices/<int:id>', methods=['GET'])
@login_required
def get_device(id):
    columns = ['id', 'device_code', 'device_name', 'device_type', 'brand', 'model', 'specification', 'purchase_date', 'price', 'location', 'manager', 'status', 'remark', 'created_at', 'updated_at']
    data = execute_select_one('devices', columns, id)
    return jsonify({'code': 200, 'data': data})

@app.route('/api/devices', methods=['POST'])
@admin_required
def create_device():
    data = request.get_json()
    insert_data = {
        'device_code': data.get('device_code', ''),
        'device_name': data.get('device_name', ''),
        'device_type': data.get('device_type', ''),
        'brand': data.get('brand', ''),
        'model': data.get('model', ''),
        'specification': data.get('specification', ''),
        'purchase_date': data.get('purchase_date'),
        'price': data.get('price', 0),
        'location': data.get('location', ''),
        'manager': data.get('manager', ''),
        'status': data.get('status', 'normal'),
        'remark': data.get('remark', '')
    }
    new_id = execute_insert('devices', insert_data)
    return jsonify({'code': 200, 'message': '创建成功', 'data': {'id': new_id}})

@app.route('/api/devices/<int:id>', methods=['PUT'])
@admin_required
def update_device(id):
    data = request.get_json()
    update_data = {}
    for key in ['device_code', 'device_name', 'device_type', 'brand', 'model', 'specification', 'purchase_date', 'price', 'location', 'manager', 'status', 'remark']:
        if key in data:
            update_data[key] = data[key]
    execute_update('devices', update_data, id)
    return jsonify({'code': 200, 'message': '更新成功'})

@app.route('/api/devices/<int:id>', methods=['DELETE'])
@admin_required
def delete_device(id):
    execute_delete('devices', id)
    return jsonify({'code': 200, 'message': '删除成功'})

@app.route('/api/employees', methods=['GET'])
@login_required
def get_employees_list():
    page = int(request.args.get('page', 1))
    page_size = int(request.args.get('page_size', 10))
    keyword = request.args.get('keyword', '')
    department = request.args.get('department', '')
    
    search_columns = ['emp_no', 'name', 'phone', 'email', 'department', 'position']
    extra_where = None
    if department:
        extra_where = ("department = %s", [department])
    
    columns = ['id', 'emp_no', 'name', 'gender', 'birthday', 'phone', 'email', 'department', 'position', 'education', 'entry_date', 'status', 'created_at']
    result = get_paginated_list('employees', columns, search_columns, page, page_size, keyword, extra_where)
    return jsonify({'code': 200, 'data': result})

@app.route('/api/employees/<int:id>', methods=['GET'])
@login_required
def get_employee(id):
    columns = ['id', 'emp_no', 'name', 'gender', 'birthday', 'phone', 'email', 'department', 'position', 'education', 'entry_date', 'id_card', 'address', 'status', 'remark', 'created_at', 'updated_at']
    data = execute_select_one('employees', columns, id)
    return jsonify({'code': 200, 'data': data})

@app.route('/api/employees', methods=['POST'])
@admin_required
def create_employee():
    data = request.get_json()
    insert_data = {
        'emp_no': data.get('emp_no', ''),
        'name': data.get('name', ''),
        'gender': data.get('gender', ''),
        'birthday': data.get('birthday'),
        'phone': data.get('phone', ''),
        'email': data.get('email', ''),
        'department': data.get('department', ''),
        'position': data.get('position', ''),
        'education': data.get('education', ''),
        'entry_date': data.get('entry_date'),
        'id_card': data.get('id_card', ''),
        'address': data.get('address', ''),
        'status': data.get('status', 1),
        'remark': data.get('remark', '')
    }
    new_id = execute_insert('employees', insert_data)
    return jsonify({'code': 200, 'message': '创建成功', 'data': {'id': new_id}})

@app.route('/api/employees/<int:id>', methods=['PUT'])
@admin_required
def update_employee(id):
    data = request.get_json()
    update_data = {}
    for key in ['emp_no', 'name', 'gender', 'birthday', 'phone', 'email', 'department', 'position', 'education', 'entry_date', 'id_card', 'address', 'status', 'remark']:
        if key in data:
            update_data[key] = data[key]
    execute_update('employees', update_data, id)
    return jsonify({'code': 200, 'message': '更新成功'})

@app.route('/api/employees/<int:id>', methods=['DELETE'])
@admin_required
def delete_employee(id):
    execute_delete('employees', id)
    return jsonify({'code': 200, 'message': '删除成功'})

@app.route('/api/services', methods=['GET'])
@login_required
def get_services_list():
    page = int(request.args.get('page', 1))
    page_size = int(request.args.get('page_size', 10))
    keyword = request.args.get('keyword', '')
    service_type = request.args.get('service_type', '')
    
    search_columns = ['service_code', 'service_name', 'service_type', 'description', 'provider', 'contact_person', 'contact_phone']
    extra_where = None
    if service_type:
        extra_where = ("service_type = %s", [service_type])
    
    columns = ['id', 'service_code', 'service_name', 'service_type', 'description', 'provider', 'contact_person', 'contact_phone', 'service_area', 'service_hours', 'fee', 'status', 'created_at']
    result = get_paginated_list('services', columns, search_columns, page, page_size, keyword, extra_where)
    return jsonify({'code': 200, 'data': result})

@app.route('/api/services/<int:id>', methods=['GET'])
@login_required
def get_service(id):
    columns = ['id', 'service_code', 'service_name', 'service_type', 'description', 'provider', 'contact_person', 'contact_phone', 'service_area', 'service_hours', 'fee', 'status', 'remark', 'created_at', 'updated_at']
    data = execute_select_one('services', columns, id)
    return jsonify({'code': 200, 'data': data})

@app.route('/api/services', methods=['POST'])
@admin_required
def create_service():
    data = request.get_json()
    insert_data = {
        'service_code': data.get('service_code', ''),
        'service_name': data.get('service_name', ''),
        'service_type': data.get('service_type', ''),
        'description': data.get('description', ''),
        'provider': data.get('provider', ''),
        'contact_person': data.get('contact_person', ''),
        'contact_phone': data.get('contact_phone', ''),
        'service_area': data.get('service_area', ''),
        'service_hours': data.get('service_hours', ''),
        'fee': data.get('fee', 0),
        'status': data.get('status', 1),
        'remark': data.get('remark', '')
    }
    new_id = execute_insert('services', insert_data)
    return jsonify({'code': 200, 'message': '创建成功', 'data': {'id': new_id}})

@app.route('/api/services/<int:id>', methods=['PUT'])
@admin_required
def update_service(id):
    data = request.get_json()
    update_data = {}
    for key in ['service_code', 'service_name', 'service_type', 'description', 'provider', 'contact_person', 'contact_phone', 'service_area', 'service_hours', 'fee', 'status', 'remark']:
        if key in data:
            update_data[key] = data[key]
    execute_update('services', update_data, id)
    return jsonify({'code': 200, 'message': '更新成功'})

@app.route('/api/services/<int:id>', methods=['DELETE'])
@admin_required
def delete_service(id):
    execute_delete('services', id)
    return jsonify({'code': 200, 'message': '删除成功'})

@app.route('/api/software', methods=['GET'])
@login_required
def get_software_list():
    page = int(request.args.get('page', 1))
    page_size = int(request.args.get('page_size', 10))
    keyword = request.args.get('keyword', '')
    software_type = request.args.get('software_type', '')
    
    search_columns = ['software_code', 'software_name', 'software_type', 'version', 'developer', 'license_type', 'manager']
    extra_where = None
    if software_type:
        extra_where = ("software_type = %s", [software_type])
    
    columns = ['id', 'software_code', 'software_name', 'software_type', 'version', 'developer', 'license_type', 'license_count', 'purchase_date', 'expire_date', 'price', 'manager', 'status', 'created_at']
    result = get_paginated_list('software', columns, search_columns, page, page_size, keyword, extra_where)
    return jsonify({'code': 200, 'data': result})

@app.route('/api/software/<int:id>', methods=['GET'])
@login_required
def get_software_item(id):
    columns = ['id', 'software_code', 'software_name', 'software_type', 'version', 'developer', 'license_type', 'license_count', 'purchase_date', 'expire_date', 'price', 'install_path', 'manager', 'status', 'remark', 'created_at', 'updated_at']
    data = execute_select_one('software', columns, id)
    return jsonify({'code': 200, 'data': data})

@app.route('/api/software', methods=['POST'])
@admin_required
def create_software():
    data = request.get_json()
    insert_data = {
        'software_code': data.get('software_code', ''),
        'software_name': data.get('software_name', ''),
        'software_type': data.get('software_type', ''),
        'version': data.get('version', ''),
        'developer': data.get('developer', ''),
        'license_type': data.get('license_type', ''),
        'license_count': data.get('license_count', 1),
        'purchase_date': data.get('purchase_date'),
        'expire_date': data.get('expire_date'),
        'price': data.get('price', 0),
        'install_path': data.get('install_path', ''),
        'manager': data.get('manager', ''),
        'status': data.get('status', 1),
        'remark': data.get('remark', '')
    }
    new_id = execute_insert('software', insert_data)
    return jsonify({'code': 200, 'message': '创建成功', 'data': {'id': new_id}})

@app.route('/api/software/<int:id>', methods=['PUT'])
@admin_required
def update_software(id):
    data = request.get_json()
    update_data = {}
    for key in ['software_code', 'software_name', 'software_type', 'version', 'developer', 'license_type', 'license_count', 'purchase_date', 'expire_date', 'price', 'install_path', 'manager', 'status', 'remark']:
        if key in data:
            update_data[key] = data[key]
    execute_update('software', update_data, id)
    return jsonify({'code': 200, 'message': '更新成功'})

@app.route('/api/software/<int:id>', methods=['DELETE'])
@admin_required
def delete_software(id):
    execute_delete('software', id)
    return jsonify({'code': 200, 'message': '删除成功'})

@app.route('/api/accessories', methods=['GET'])
@login_required
def get_accessories_list():
    page = int(request.args.get('page', 1))
    page_size = int(request.args.get('page_size', 10))
    keyword = request.args.get('keyword', '')
    accessory_type = request.args.get('accessory_type', '')
    
    search_columns = ['accessory_code', 'accessory_name', 'accessory_type', 'brand', 'model', 'location', 'manager']
    extra_where = None
    if accessory_type:
        extra_where = ("accessory_type = %s", [accessory_type])
    
    columns = ['id', 'accessory_code', 'accessory_name', 'accessory_type', 'brand', 'model', 'specification', 'unit', 'price', 'stock_quantity', 'min_stock', 'location', 'manager', 'status', 'created_at']
    result = get_paginated_list('accessories', columns, search_columns, page, page_size, keyword, extra_where)
    return jsonify({'code': 200, 'data': result})

@app.route('/api/accessories/<int:id>', methods=['GET'])
@login_required
def get_accessory(id):
    columns = ['id', 'accessory_code', 'accessory_name', 'accessory_type', 'brand', 'model', 'specification', 'unit', 'price', 'stock_quantity', 'min_stock', 'location', 'manager', 'status', 'remark', 'created_at', 'updated_at']
    data = execute_select_one('accessories', columns, id)
    return jsonify({'code': 200, 'data': data})

@app.route('/api/accessories', methods=['POST'])
@admin_required
def create_accessory():
    data = request.get_json()
    insert_data = {
        'accessory_code': data.get('accessory_code', ''),
        'accessory_name': data.get('accessory_name', ''),
        'accessory_type': data.get('accessory_type', ''),
        'brand': data.get('brand', ''),
        'model': data.get('model', ''),
        'specification': data.get('specification', ''),
        'unit': data.get('unit', ''),
        'price': data.get('price', 0),
        'stock_quantity': data.get('stock_quantity', 0),
        'min_stock': data.get('min_stock', 10),
        'location': data.get('location', ''),
        'manager': data.get('manager', ''),
        'status': data.get('status', 1),
        'remark': data.get('remark', '')
    }
    new_id = execute_insert('accessories', insert_data)
    return jsonify({'code': 200, 'message': '创建成功', 'data': {'id': new_id}})

@app.route('/api/accessories/<int:id>', methods=['PUT'])
@admin_required
def update_accessory(id):
    data = request.get_json()
    update_data = {}
    for key in ['accessory_code', 'accessory_name', 'accessory_type', 'brand', 'model', 'specification', 'unit', 'price', 'stock_quantity', 'min_stock', 'location', 'manager', 'status', 'remark']:
        if key in data:
            update_data[key] = data[key]
    execute_update('accessories', update_data, id)
    return jsonify({'code': 200, 'message': '更新成功'})

@app.route('/api/accessories/<int:id>', methods=['DELETE'])
@admin_required
def delete_accessory(id):
    execute_delete('accessories', id)
    return jsonify({'code': 200, 'message': '删除成功'})

@app.route('/api/consumables', methods=['GET'])
@login_required
def get_consumables_list():
    page = int(request.args.get('page', 1))
    page_size = int(request.args.get('page_size', 10))
    keyword = request.args.get('keyword', '')
    consumable_type = request.args.get('consumable_type', '')
    
    search_columns = ['consumable_code', 'consumable_name', 'consumable_type', 'brand', 'model', 'location', 'manager']
    extra_where = None
    if consumable_type:
        extra_where = ("consumable_type = %s", [consumable_type])
    
    columns = ['id', 'consumable_code', 'consumable_name', 'consumable_type', 'brand', 'model', 'specification', 'unit', 'price', 'stock_quantity', 'min_stock', 'location', 'manager', 'status', 'created_at']
    result = get_paginated_list('consumables', columns, search_columns, page, page_size, keyword, extra_where)
    return jsonify({'code': 200, 'data': result})

@app.route('/api/consumables/<int:id>', methods=['GET'])
@login_required
def get_consumable(id):
    columns = ['id', 'consumable_code', 'consumable_name', 'consumable_type', 'brand', 'model', 'specification', 'unit', 'price', 'stock_quantity', 'min_stock', 'location', 'manager', 'status', 'remark', 'created_at', 'updated_at']
    data = execute_select_one('consumables', columns, id)
    return jsonify({'code': 200, 'data': data})

@app.route('/api/consumables', methods=['POST'])
@admin_required
def create_consumable():
    data = request.get_json()
    insert_data = {
        'consumable_code': data.get('consumable_code', ''),
        'consumable_name': data.get('consumable_name', ''),
        'consumable_type': data.get('consumable_type', ''),
        'brand': data.get('brand', ''),
        'model': data.get('model', ''),
        'specification': data.get('specification', ''),
        'unit': data.get('unit', ''),
        'price': data.get('price', 0),
        'stock_quantity': data.get('stock_quantity', 0),
        'min_stock': data.get('min_stock', 20),
        'location': data.get('location', ''),
        'manager': data.get('manager', ''),
        'status': data.get('status', 1),
        'remark': data.get('remark', '')
    }
    new_id = execute_insert('consumables', insert_data)
    return jsonify({'code': 200, 'message': '创建成功', 'data': {'id': new_id}})

@app.route('/api/consumables/<int:id>', methods=['PUT'])
@admin_required
def update_consumable(id):
    data = request.get_json()
    update_data = {}
    for key in ['consumable_code', 'consumable_name', 'consumable_type', 'brand', 'model', 'specification', 'unit', 'price', 'stock_quantity', 'min_stock', 'location', 'manager', 'status', 'remark']:
        if key in data:
            update_data[key] = data[key]
    execute_update('consumables', update_data, id)
    return jsonify({'code': 200, 'message': '更新成功'})

@app.route('/api/consumables/<int:id>', methods=['DELETE'])
@admin_required
def delete_consumable(id):
    execute_delete('consumables', id)
    return jsonify({'code': 200, 'message': '删除成功'})

@app.route('/api/users', methods=['GET'])
@admin_required
def get_users_list():
    page = int(request.args.get('page', 1))
    page_size = int(request.args.get('page_size', 10))
    keyword = request.args.get('keyword', '')
    role = request.args.get('role', '')
    
    search_columns = ['username', 'name', 'phone', 'email', 'department']
    extra_where = None
    if role:
        extra_where = ("role = %s", [role])
    
    columns = ['id', 'username', 'name', 'role', 'phone', 'email', 'department', 'status', 'created_at']
    result = get_paginated_list('users', columns, search_columns, page, page_size, keyword, extra_where)
    return jsonify({'code': 200, 'data': result})

@app.route('/api/users/<int:id>', methods=['GET'])
@admin_required
def get_user(id):
    columns = ['id', 'username', 'name', 'role', 'phone', 'email', 'department', 'avatar', 'status', 'created_at', 'updated_at']
    data = execute_select_one('users', columns, id)
    return jsonify({'code': 200, 'data': data})

@app.route('/api/users', methods=['POST'])
@admin_required
def create_user():
    data = request.get_json()
    password = data.get('password', '123456')
    password_md5 = hashlib.md5(password.encode()).hexdigest()
    
    insert_data = {
        'username': data.get('username', ''),
        'password': password_md5,
        'name': data.get('name', ''),
        'role': data.get('role', 'user'),
        'phone': data.get('phone', ''),
        'email': data.get('email', ''),
        'department': data.get('department', ''),
        'status': data.get('status', 1)
    }
    try:
        new_id = execute_insert('users', insert_data)
        return jsonify({'code': 200, 'message': '创建成功', 'data': {'id': new_id}})
    except Exception as e:
        return jsonify({'code': 500, 'message': '用户名已存在'})

@app.route('/api/users/<int:id>', methods=['PUT'])
@admin_required
def update_user(id):
    data = request.get_json()
    update_data = {}
    for key in ['username', 'name', 'role', 'phone', 'email', 'department', 'status']:
        if key in data:
            update_data[key] = data[key]
    if 'password' in data and data['password']:
        update_data['password'] = hashlib.md5(data['password'].encode()).hexdigest()
    execute_update('users', update_data, id)
    return jsonify({'code': 200, 'message': '更新成功'})

@app.route('/api/users/<int:id>', methods=['DELETE'])
@admin_required
def delete_user(id):
    if id == session.get('user_id'):
        return jsonify({'code': 400, 'message': '不能删除当前登录用户'})
    execute_delete('users', id)
    return jsonify({'code': 200, 'message': '删除成功'})

@app.route('/api/profile', methods=['GET'])
@login_required
def get_profile():
    columns = ['id', 'username', 'name', 'role', 'phone', 'email', 'department', 'avatar', 'created_at', 'updated_at']
    data = execute_select_one('users', columns, session['user_id'])
    return jsonify({'code': 200, 'data': data})

@app.route('/api/profile', methods=['PUT'])
@login_required
def update_profile():
    data = request.get_json()
    update_data = {}
    for key in ['name', 'phone', 'email', 'department']:
        if key in data:
            update_data[key] = data[key]
    if 'password' in data and data['password']:
        update_data['password'] = hashlib.md5(data['password'].encode()).hexdigest()
    execute_update('users', update_data, session['user_id'])
    return jsonify({'code': 200, 'message': '更新成功'})

@app.route('/api/settings', methods=['GET'])
@login_required
def get_settings():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM settings ORDER BY setting_group, id")
    settings = cursor.fetchall()
    cursor.close()
    conn.close()
    
    result = {}
    for setting in serialize_rows(settings):
        result[setting['setting_key']] = setting
    
    return jsonify({'code': 200, 'data': result})

@app.route('/api/settings', methods=['PUT'])
@admin_required
def update_settings():
    data = request.get_json()
    conn = get_db_connection()
    cursor = conn.cursor()
    
    for key, value in data.items():
        cursor.execute("UPDATE settings SET setting_value = %s WHERE setting_key = %s", [value, key])
    
    conn.commit()
    cursor.close()
    conn.close()
    
    return jsonify({'code': 200, 'message': '设置更新成功'})

@app.route('/api/menus', methods=['GET'])
@login_required
def get_menus():
    role = session.get('user_role')
    is_admin = role == 'admin'
    
    menus = []
    menus.append({'id': 'home', 'title': '首页信息', 'icon': 'home', 'path': '/home'})
    menus.append({'id': 'profile', 'title': '个人中心', 'icon': 'user', 'path': '/profile'})
    
    if is_admin:
        menus.append({'id': 'devices', 'title': '设备信息', 'icon': 'server', 'path': '/devices'})
        menus.append({'id': 'employees', 'title': '员工信息', 'icon': 'team', 'path': '/employees'})
        menus.append({'id': 'services', 'title': '服务资料', 'icon': 'service', 'path': '/services'})
        menus.append({'id': 'software', 'title': '软件信息', 'icon': 'app', 'path': '/software'})
        menus.append({'id': 'accessories', 'title': '配件信息', 'icon': 'tool', 'path': '/accessories'})
        menus.append({'id': 'consumables', 'title': '办公耗材', 'icon': 'file-text', 'path': '/consumables'})
        menus.append({'id': 'users', 'title': '管理员账号', 'icon': 'user-add', 'path': '/users'})
        menus.append({'id': 'settings', 'title': '系统设置', 'icon': 'setting', 'path': '/settings'})
    
    return jsonify({'code': 200, 'data': menus})

if __name__ == '__main__':
    print("=" * 60)
    print("高校资料管理系统")
    print("=" * 60)
    print("系统启动中...")
    print("请确保已完成以下步骤:")
    print("1. 创建虚拟环境并安装依赖: pip install -r requirements.txt")
    print("2. 初始化数据库: python database_init.py")
    print("3. 访问地址: http://localhost:5000")
    print("=" * 60)
    print("默认账号:")
    print("管理员: admin / admin123")
    print("普通用户: user01 / user123")
    print("=" * 60)
    app.run(host='0.0.0.0', port=5000, debug=True)
