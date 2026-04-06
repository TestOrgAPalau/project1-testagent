const API_BASE = 'http://localhost:5000/api';

// Set today's date as default
document.getElementById('date').valueAsDate = new Date();

// Event Listeners
document.getElementById('expenseForm').addEventListener('submit', addExpense);
document.getElementById('applyFiltersBtn').addEventListener('click', filterExpenses);
document.getElementById('resetFiltersBtn').addEventListener('click', resetFilters);
document.getElementById('clearBtn').addEventListener('click', clearAllExpenses);

// Load expenses on page load
document.addEventListener('DOMContentLoaded', loadExpenses);

async function loadExpenses() {
    try {
        const response = await fetch(`${API_BASE}/expenses`);
        const expenses = await response.json();
        displayExpenses(expenses);
        updateSummary();
    } catch (error) {
        console.error('Error loading expenses:', error);
        showAlert('Error loading expenses', 'error');
    }
}

function displayExpenses(expenses) {
    const tbody = document.getElementById('expensesBody');
    
    if (expenses.length === 0) {
        tbody.innerHTML = '<tr class="empty-row"><td colspan="5">No expenses yet. Add one to get started!</td></tr>';
        return;
    }
    
    tbody.innerHTML = expenses.map(expense => `
        <tr>
            <td>${formatDate(expense.date)}</td>
            <td>${escapeHtml(expense.description)}</td>
            <td><span class="category-badge category-${expense.category}">${expense.category}</span></td>
            <td>$${parseFloat(expense.amount).toFixed(2)}</td>
            <td>
                <button class="btn-delete" onclick="deleteExpense(${expense.id})">Delete</button>
            </td>
        </tr>
    `).join('');
}

async function addExpense(e) {
    e.preventDefault();
    
    const expense = {
        description: document.getElementById('description').value,
        amount: parseFloat(document.getElementById('amount').value),
        category: document.getElementById('category').value,
        date: document.getElementById('date').value
    };
    
    try {
        const response = await fetch(`${API_BASE}/expenses`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(expense)
        });
        
        if (!response.ok) {
            const error = await response.json();
            throw new Error(error.error || 'Failed to add expense');
        }
        
        showAlert('Expense added successfully!', 'success');
        document.getElementById('expenseForm').reset();
        document.getElementById('date').valueAsDate = new Date();
        loadExpenses();
    } catch (error) {
        console.error('Error adding expense:', error);
        showAlert(error.message, 'error');
    }
}

async function deleteExpense(id) {
    if (!confirm('Are you sure you want to delete this expense?')) return;
    
    try {
        const response = await fetch(`${API_BASE}/expenses/${id}`, {
            method: 'DELETE'
        });
        
        if (!response.ok) {
            throw new Error('Failed to delete expense');
        }
        
        showAlert('Expense deleted successfully!', 'success');
        loadExpenses();
    } catch (error) {
        console.error('Error deleting expense:', error);
        showAlert('Error deleting expense', 'error');
    }
}

async function filterExpenses() {
    const q = document.getElementById('searchQuery').value.trim();
    const category = document.getElementById('filterCategory').value;
    const startDate = document.getElementById('filterStartDate').value;
    const endDate = document.getElementById('filterEndDate').value;
    const minAmount = document.getElementById('filterMinAmount').value;
    const maxAmount = document.getElementById('filterMaxAmount').value;

    const params = new URLSearchParams();
    if (q) params.append('q', q);
    if (category) params.append('category', category);
    if (startDate) params.append('start_date', startDate);
    if (endDate) params.append('end_date', endDate);
    if (minAmount) params.append('min_amount', minAmount);
    if (maxAmount) params.append('max_amount', maxAmount);

    const hasFilters = params.toString().length > 0;

    try {
        const url = hasFilters
            ? `${API_BASE}/expenses/filter?${params.toString()}`
            : `${API_BASE}/expenses`;
        const response = await fetch(url);
        const expenses = await response.json();
        displayExpenses(expenses);
        updateSummary();
    } catch (error) {
        console.error('Error filtering expenses:', error);
        showAlert('Error filtering expenses', 'error');
    }
}

function resetFilters() {
    document.getElementById('searchQuery').value = '';
    document.getElementById('filterCategory').value = '';
    document.getElementById('filterStartDate').value = '';
    document.getElementById('filterEndDate').value = '';
    document.getElementById('filterMinAmount').value = '';
    document.getElementById('filterMaxAmount').value = '';
    loadExpenses();
}

async function clearAllExpenses() {
    if (!confirm('Are you sure you want to delete ALL expenses? This cannot be undone!')) return;
    
    try {
        const response = await fetch(`${API_BASE}/expenses`);
        const expenses = await response.json();
        
        for (const expense of expenses) {
            await fetch(`${API_BASE}/expenses/${expense.id}`, {
                method: 'DELETE'
            });
        }
        
        showAlert('All expenses deleted successfully!', 'success');
        loadExpenses();
    } catch (error) {
        console.error('Error clearing expenses:', error);
        showAlert('Error clearing expenses', 'error');
    }
}

async function updateSummary() {
    try {
        const response = await fetch(`${API_BASE}/expenses/summary/stats`);
        const summary = await response.json();
        
        document.getElementById('totalAmount').textContent = `$${parseFloat(summary.total_amount).toFixed(2)}`;
        document.getElementById('totalCount').textContent = summary.total_count;
    } catch (error) {
        console.error('Error updating summary:', error);
    }
}

function formatDate(dateString) {
    const options = { year: 'numeric', month: 'short', day: 'numeric' };
    return new Date(dateString).toLocaleDateString('en-US', options);
}

function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

function showAlert(message, type) {
    const alertDiv = document.createElement('div');
    alertDiv.className = `alert alert-${type}`;
    alertDiv.textContent = message;
    
    const container = document.querySelector('.container');
    container.insertBefore(alertDiv, container.firstChild);
    
    setTimeout(() => {
        alertDiv.remove();
    }, 3000);
}
