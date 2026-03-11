# Expense Tracker Application

A full-stack web application for managing personal expenses with a Flask backend and interactive HTML/CSS/JavaScript frontend.

## Project Structure

```
Project1/
├── app/
│   ├── __init__.py            # Application factory (create_app)
│   ├── models/
│   │   ├── __init__.py
│   │   └── expense.py         # DB connection & schema initialisation
│   ├── routes/
│   │   ├── __init__.py
│   │   └── expenses.py        # Flask Blueprint — all API & page routes
│   ├── static/
│   │   ├── style.css          # Frontend styling
│   │   └── script.js          # Frontend JavaScript
│   └── templates/
│       └── index.html         # Frontend HTML
├── tests/
│   └── __init__.py
├── config.py                  # Configuration (database path, etc.)
├── run.py                     # Application entry point
├── requirements.txt           # Python dependencies
└── sonar-project.properties   # SonarQube configuration
```

## Setup & Installation

1. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Run the application:**
   ```bash
   python run.py
   ```

3. **Open in browser:**
   Visit `http://localhost:5000` in your web browser

## Features

### Backend API Endpoints

**Expenses Management:**
- `GET /api/expenses` - List all expenses
- `POST /api/expenses` - Add new expense
- `GET /api/expenses/<id>` - Get single expense
- `PUT /api/expenses/<id>` - Update expense
- `DELETE /api/expenses/<id>` - Delete expense

**Analytics:**
- `GET /api/expenses/summary/stats` - Get total amount, count, and breakdown by category
- `GET /api/expenses/filter` - Filter by category or date range
- `GET /api/categories` - Get all unique categories

### Frontend Features

- ✅ Add new expenses with description, amount, category, and date
- ✅ View all expenses in a table with sorting
- ✅ Filter expenses by category
- ✅ Delete individual expenses or clear all
- ✅ Real-time summary showing total amount and expense count
- ✅ Category badges with color coding
- ✅ Responsive design

## Testing Your Agents

This application is perfect for testing agents because it provides:

1. **Multiple Operations:**
   - Create (POST)
   - Read (GET)
   - Update (PUT)
   - Delete (DELETE)

2. **Complex Scenarios:**
   - "Add 5 expenses for different categories"
   - "Find all Food expenses and calculate the total"
   - "Delete all expenses from last week"
   - "Get a summary and filter by category"
   - "Update an expense and verify the change"

3. **Data Validation:**
   - Amounts must be positive
   - Required fields validation
   - Date format requirements

4. **Request/Response Patterns:**
   - JSON request/response bodies
   - Error handling with appropriate status codes
   - Paginated or filtered results

## Database

The application uses SQLite with a single `expenses` table:
- `id` - Primary key
- `description` - Expense description
- `amount` - Amount in dollars
- `category` - Category (Food, Transport, Entertainment, Shopping, Utilities, Health, Other)
- `date` - Expense date
- `created_at` - Timestamp of creation

The database file (`expenses.db`) is created automatically on first run.

## API Request Examples

### Add an Expense
```bash
curl -X POST http://localhost:5000/api/expenses \
  -H "Content-Type: application/json" \
  -d '{
    "description": "Lunch at cafe",
    "amount": 12.50,
    "category": "Food",
    "date": "2024-01-15"
  }'
```

### Get All Expenses
```bash
curl http://localhost:5000/api/expenses
```

### Filter by Category
```bash
curl "http://localhost:5000/api/expenses/filter?category=Food"
```

### Get Summary Stats
```bash
curl http://localhost:5000/api/expenses/summary/stats
```

### Delete an Expense
```bash
curl -X DELETE http://localhost:5000/api/expenses/1
```

## Technology Stack

- **Backend:** Flask 2.3.3, Python 3.x
- **Database:** SQLite3
- **Frontend:** HTML5, CSS3, Vanilla JavaScript
- **CORS:** Enabled for API testing

## Notes for Agent Testing

- The API runs on `http://localhost:5000`
- All responses are in JSON format
- The app initializes the database on first run
- Frontend communicates with backend via fetch API
- Perfect for testing multi-step agent workflows
