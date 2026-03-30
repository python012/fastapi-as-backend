/**
 * FastAPI 前端交互示例
 * 
 * 本文件演示如何使用原生 JavaScript 与 FastAPI 后端进行交互：
 * - 使用 Fetch API 发送 HTTP 请求
 * - 处理 JSON 响应
 * - 错误处理和用户反馈
 * - DOM 操作更新界面
 */

// ==================== API 基础配置 ====================

const API_BASE = '/api';  // API 基础路径

// ==================== 通用工具函数 ====================

/**
 * 封装 fetch 请求，统一处理错误和响应
 * @param {string} url - 请求 URL
 * @param {Object} options - fetch 选项
 * @returns {Promise<any>} 响应数据
 */
async function fetchAPI(url, options = {}) {
    // 设置默认请求头
    const defaultOptions = {
        headers: {
            'Content-Type': 'application/json',
        },
    };
    
    // 合并选项
    const config = { ...defaultOptions, ...options };
    
    try {
        const response = await fetch(`${API_BASE}${url}`, config);
        
        // 解析 JSON 响应
        const data = await response.json();
        
        // 检查响应状态
        if (!response.ok) {
            // API 返回错误信息
            throw new Error(data.detail || data.message || '请求失败');
        }
        
        return data;
    } catch (error) {
        console.error('API 请求错误:', error);
        throw error;
    }
}

/**
 * 显示提示消息
 * @param {string} message - 消息内容
 * @param {string} type - 消息类型：success 或 error
 */
function showAlert(message, type = 'success') {
    const container = document.getElementById('health-status');
    const alert = document.createElement('div');
    alert.className = `alert alert-${type}`;
    alert.textContent = message;
    
    container.appendChild(alert);
    
    // 3 秒后自动移除
    setTimeout(() => {
        alert.remove();
    }, 3000);
}

// ==================== 健康检查 ====================

/**
 * 检查后端服务健康状态
 */
async function checkHealth() {
    try {
        const data = await fetchAPI('/health');
        showAlert(
            `✅ 服务正常 | 版本：${data.version} | 时间：${new Date(data.timestamp).toLocaleString()}`,
            'success'
        );
    } catch (error) {
        showAlert(`❌ 服务异常：${error.message}`, 'error');
    }
}

// ==================== 用户管理 ====================

/**
 * 加载用户列表
 */
async function loadUsers() {
    try {
        const users = await fetchAPI('/users/');
        renderUserTable(users);
    } catch (error) {
        showAlert(`加载用户失败：${error.message}`, 'error');
    }
}

/**
 * 渲染用户表格
 * @param {Array} users - 用户数组
 */
function renderUserTable(users) {
    const tbody = document.getElementById('user-table-body');
    
    if (users.length === 0) {
        tbody.innerHTML = `
            <tr>
                <td colspan="5" class="empty-state">
                    <div>暂无用户数据，请创建新用户</div>
                </td>
            </tr>
        `;
        return;
    }
    
    tbody.innerHTML = users.map(user => `
        <tr>
            <td>${user.id}</td>
            <td>${escapeHtml(user.username)}</td>
            <td>${escapeHtml(user.email)}</td>
            <td>
                <span class="badge ${user.is_active ? 'badge-success' : 'badge-error'}">
                    ${user.is_active ? '活跃' : '禁用'}
                </span>
            </td>
            <td>
                <button onclick="deleteUser(${user.id})" class="btn btn-danger btn-sm">
                    删除
                </button>
            </td>
        </tr>
    `).join('');
}

/**
 * 创建新用户
 * @param {Event} event - 表单提交事件
 */
async function handleUserSubmit(event) {
    event.preventDefault();  // 阻止表单默认提交行为
    
    // 收集表单数据
    const formData = {
        username: document.getElementById('username').value,
        email: document.getElementById('email').value,
        full_name: document.getElementById('full_name').value || null,
        password: document.getElementById('password').value,
    };
    
    try {
        const user = await fetchAPI('/users/', {
            method: 'POST',
            body: JSON.stringify(formData),
        });
        
        showAlert(`✅ 用户 "${user.username}" 创建成功！`);
        
        // 重置表单
        document.getElementById('user-form').reset();
        
        // 刷新用户列表
        loadUsers();
    } catch (error) {
        showAlert(`创建用户失败：${error.message}`, 'error');
    }
}

/**
 * 删除用户
 * @param {number} userId - 用户 ID
 */
async function deleteUser(userId) {
    if (!confirm(`确定要删除用户 ID ${userId} 吗？`)) {
        return;
    }
    
    try {
        const result = await fetchAPI(`/users/${userId}`, {
            method: 'DELETE',
        });
        
        showAlert(result.message);
        loadUsers();
    } catch (error) {
        showAlert(`删除失败：${error.message}`, 'error');
    }
}

// ==================== 物品管理 ====================

/**
 * 加载物品列表
 */
async function loadItems() {
    try {
        const keyword = document.getElementById('item-search').value;
        // 带查询参数的请求
        const url = keyword ? `/items/?keyword=${encodeURIComponent(keyword)}` : '/items/';
        const items = await fetchAPI(url);
        renderItemTable(items);
    } catch (error) {
        showAlert(`加载物品失败：${error.message}`, 'error');
    }
}

/**
 * 渲染物品表格
 * @param {Array} items - 物品数组
 */
function renderItemTable(items) {
    const tbody = document.getElementById('item-table-body');
    
    if (items.length === 0) {
        tbody.innerHTML = `
            <tr>
                <td colspan="5" class="empty-state">
                    <div>暂无物品数据</div>
                </td>
            </tr>
        `;
        return;
    }
    
    tbody.innerHTML = items.map(item => `
        <tr>
            <td>${item.id}</td>
            <td>${escapeHtml(item.name)}</td>
            <td>¥${item.price.toFixed(2)}</td>
            <td>${item.owner_id}</td>
            <td>
                <button onclick="deleteItem(${item.id})" class="btn btn-danger btn-sm">
                    删除
                </button>
            </td>
        </tr>
    `).join('');
}

/**
 * 创建新物品
 * @param {Event} event - 表单提交事件
 */
async function handleItemSubmit(event) {
    event.preventDefault();
    
    const formData = {
        name: document.getElementById('item-name').value,
        description: document.getElementById('item-description').value || null,
        price: parseFloat(document.getElementById('item-price').value),
    };
    
    const owner_id = parseInt(document.getElementById('owner-id').value);
    
    try {
        // POST 请求带查询参数
        const item = await fetchAPI(`/items/?owner_id=${owner_id}`, {
            method: 'POST',
            body: JSON.stringify(formData),
        });
        
        showAlert(`✅ 物品 "${item.name}" 创建成功！`);
        
        document.getElementById('item-form').reset();
        loadItems();
    } catch (error) {
        showAlert(`创建物品失败：${error.message}`, 'error');
    }
}

/**
 * 删除物品
 * @param {number} itemId - 物品 ID
 */
async function deleteItem(itemId) {
    if (!confirm(`确定要删除物品 ID ${itemId} 吗？`)) {
        return;
    }
    
    try {
        const result = await fetchAPI(`/items/${itemId}`, {
            method: 'DELETE',
        });
        
        showAlert(result.message);
        loadItems();
    } catch (error) {
        showAlert(`删除失败：${error.message}`, 'error');
    }
}

// ==================== 工具函数 ====================

/**
 * HTML 转义，防止 XSS 攻击
 * @param {string} text - 原始文本
 * @returns {string} 转义后的文本
 */
function escapeHtml(text) {
    if (!text) return '';
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

// ==================== 事件绑定 ====================

// 页面加载完成后初始化
document.addEventListener('DOMContentLoaded', () => {
    // 绑定用户表单提交事件
    document.getElementById('user-form').addEventListener('submit', handleUserSubmit);
    
    // 绑定物品表单提交事件
    document.getElementById('item-form').addEventListener('submit', handleItemSubmit);
    
    // 绑定搜索框输入事件（防抖）
    let searchTimeout;
    document.getElementById('item-search').addEventListener('input', () => {
        clearTimeout(searchTimeout);
        searchTimeout = setTimeout(loadItems, 300);  // 300ms 防抖
    });
    
    // 初始化加载数据
    loadUsers();
    loadItems();
    
    // 自动进行健康检查
    checkHealth();
});
