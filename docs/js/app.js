// ВАЖНО: после размещения Backend на Render замените этот URL на ваш
const API_URL = "http://localhost:5000";

// --- Загрузка сводки (главная) ---
async function loadSummary() {
    const incomeEl = document.getElementById('totalIncome');
    if (!incomeEl) return;
    try {
        const res = await fetch(`${API_URL}/api/summary`);
        if (!res.ok) throw new Error('Ошибка сервера');
        const data = await res.json();
        incomeEl.textContent = data.total_income.toFixed(2) + ' ₽';
        document.getElementById('totalExpense').textContent = data.total_expense.toFixed(2) + ' ₽';
        document.getElementById('balance').textContent = data.balance.toFixed(2) + ' ₽';
    } catch (e) {
        console.error(e);
        incomeEl.textContent = 'Ошибка загрузки';
    }
}

// --- Загрузка категорий для селектов ---
async function loadCategories() {
    const selects = [document.getElementById('categoryId'), document.getElementById('editCategoryId')];
    if (!selects[0] && !selects[1]) return;
    try {
        const res = await fetch(`${API_URL}/api/categories`);
        const cats = await res.json();
        selects.forEach(sel => {
            if (!sel) return;
            sel.innerHTML = '<option value="">Выберите категорию</option>' +
                cats.map(c => `<option value="${c.id}">${c.name}</option>`).join('');
        });
    } catch (e) { console.error(e); }
}

// --- Загрузка транзакций ---
async function loadTransactions() {
    const tbody = document.getElementById('transactionsTable');
    if (!tbody) return;
    const filter = document.getElementById('filterType')?.value || '';
    const url = filter ? `${API_URL}/api/transactions?type=${filter}` : `${API_URL}/api/transactions`;
    try {
        const res = await fetch(url);
        if (!res.ok) throw new Error('Ошибка сервера');
        const items = await res.json();
        tbody.innerHTML = items.map(t => `
            <tr>
                <td>${t.id}</td>
                <td>${t.date}</td>
                <td>${t.type === 'income' ? '➕ Доход' : '➖ Расход'}</td>
                <td>${t.category_name || '—'}</td>
                <td>${t.amount.toFixed(2)} ₽</td>
                <td>${t.description || ''}</td>
                <td>
                    <button class="btn btn-sm btn-warning" onclick="openEdit(${t.id})">✏️</button>
                    <button class="btn btn-sm btn-danger" onclick="deleteTransaction(${t.id})">🗑️</button>
                </td>
            </tr>
        `).join('');
    } catch (e) {
        tbody.innerHTML = '<tr><td colspan="7" class="text-danger">Ошибка загрузки данных</td></tr>';
    }
}

// --- Добавление ---
document.getElementById('addForm')?.addEventListener('submit', async (e) => {
    e.preventDefault();
    const errorDiv = document.getElementById('formError');
    errorDiv.textContent = '';
    const amount = parseFloat(document.getElementById('amount').value);
    if (!amount || amount <= 0) { errorDiv.textContent = 'Введите положительную сумму'; return; }
    const payload = {
        amount: amount,
        type: document.getElementById('type').value,
        category_id: parseInt(document.getElementById('categoryId').value),
        date: document.getElementById('date').value,
        description: document.getElementById('description').value
    };
    try {
        const res = await fetch(`${API_URL}/api/transactions`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(payload)
        });
        if (!res.ok) { const err = await res.json(); throw new Error(err.error || 'Ошибка'); }
        document.getElementById('addForm').reset();
        loadTransactions();
    } catch (e) {
        errorDiv.textContent = e.message;
    }
});

// --- Удаление ---
async function deleteTransaction(id) {
    if (!confirm('Удалить запись?')) return;
    try {
        await fetch(`${API_URL}/api/transactions/${id}`, { method: 'DELETE' });
        loadTransactions();
    } catch (e) { alert('Ошибка удаления'); }
}

// --- Редактирование ---
let editModal;
async function openEdit(id) {
    const res = await fetch(`${API_URL}/api/transactions/${id}`);
    const t = await res.json();
    document.getElementById('editId').value = t.id;
    document.getElementById('editAmount').value = t.amount;
    document.getElementById('editType').value = t.type;
    document.getElementById('editCategoryId').value = t.category_id;
    document.getElementById('editDate').value = t.date;
    document.getElementById('editDescription').value = t.description || '';
    if (!editModal) editModal = new bootstrap.Modal(document.getElementById('editModal'));
    editModal.show();
}

document.getElementById('saveEdit')?.addEventListener('click', async () => {
    const id = document.getElementById('editId').value;
    const payload = {
        amount: parseFloat(document.getElementById('editAmount').value),
        type: document.getElementById('editType').value,
        category_id: parseInt(document.getElementById('editCategoryId').value),
        date: document.getElementById('editDate').value,
        description: document.getElementById('editDescription').value
    };
    try {
        const res = await fetch(`${API_URL}/api/transactions/${id}`, {
            method: 'PUT',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(payload)
        });
        if (!res.ok) throw new Error('Ошибка');
        editModal.hide();
        loadTransactions();
    } catch (e) { alert('Ошибка сохранения'); }
});

// --- Инициализация ---
document.addEventListener('DOMContentLoaded', () => {
    loadSummary();
    loadCategories();
    loadTransactions();
    document.getElementById('filterType')?.addEventListener('change', loadTransactions);
});