# 🇲🇽 Recargas México

A beautiful, modern web application for phone top-ups in Mexico. Supports Telcel, AT&T, Movistar, and Bait carriers with Reloadly integration.

![Stack](https://img.shields.io/badge/FastAPI-009688?style=flat&logo=fastapi&logoColor=white)
![Stack](https://img.shields.io/badge/React-61DAFB?style=flat&logo=react&logoColor=black)
![Stack](https://img.shields.io/badge/Tailwind_CSS-38B2AC?style=flat&logo=tailwind-css&logoColor=white)

## ✨ Features

- 📱 Support for 4 major Mexican carriers: **Telcel**, **AT&T**, **Movistar**, **Bait**
- 💰 Preset amounts: $50, $100, $200, $300, $400, $500, $1000 MXN
- 📦 **Telcel Paquetes Amigo Sin Límite** with detailed package info
- 📊 Transaction history with status tracking
- 📥 Export transactions to Excel
- 🎨 Beautiful, responsive glassmorphism UI
- 🔄 Real-time transaction status updates

## 🚀 Quick Start

### Prerequisites

- Python 3.9+
- Node.js 18+
- Reloadly API account ([Sign up here](https://www.reloadly.com/))

### 1. Clone and Setup Backend

```bash
cd phone-topups/backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Configure environment
cp env.template .env
```

### 2. Configure Reloadly Credentials

Edit the `.env` file with your Reloadly credentials:

```env
RELOADLY_CLIENT_ID=your_client_id_here
RELOADLY_CLIENT_SECRET=your_client_secret_here
RELOADLY_SANDBOX=true
```

> 📝 Get your credentials from the [Reloadly Developer Dashboard](https://www.reloadly.com/developers)

### 3. Start Backend Server

```bash
# From backend directory
python main.py
# or
uvicorn main:app --reload --port 8000
```

The API will be available at `http://localhost:8000`

### 4. Setup Frontend

```bash
cd ../frontend

# Install dependencies
npm install

# Start development server
npm run dev
```

The app will be available at `http://localhost:5173`

## 📁 Project Structure

```
phone-topups/
├── backend/
│   ├── main.py              # FastAPI application
│   ├── database.py          # SQLite database setup
│   ├── models.py            # SQLAlchemy models
│   ├── schemas.py           # Pydantic schemas
│   ├── reloadly_service.py  # Reloadly API integration
│   ├── requirements.txt     # Python dependencies
│   └── env.template         # Environment template
│
├── frontend/
│   ├── src/
│   │   ├── App.jsx          # Main React component
│   │   ├── main.jsx         # React entry point
│   │   └── index.css        # Tailwind + custom styles
│   ├── package.json         # Node dependencies
│   ├── vite.config.js       # Vite configuration
│   ├── tailwind.config.js   # Tailwind configuration
│   └── index.html           # HTML entry point
│
└── README.md
```

## 🔌 API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/carriers` | Get available carriers |
| GET | `/api/carriers/{id}` | Get carrier details |
| POST | `/api/topup` | Execute a top-up |
| GET | `/api/transactions` | Get transaction history |
| GET | `/api/transactions/export` | Export to Excel |
| GET | `/api/operators` | Get Reloadly operators (debug) |

### Top-up Request Example

```json
{
  "phone_number": "5551234567",
  "carrier": "telcel",
  "amount": 100,
  "is_package": true,
  "package_name": "Amigo Sin Límite $100"
}
```

## 📦 Telcel Packages (Paquetes Amigo Sin Límite)

All packages include unlimited calls, SMS, and social media:

| Price | Duration | Data |
|-------|----------|------|
| $50 | 7 days | 500 MB |
| $100 | 15 days | 2.25 GB |
| $150 | 25 days | 3.75 GB |
| $200 | 30 days | 7 GB |
| $300 | 30 days | 11 GB |
| $500 | 30 days | 16 GB |

## 🔧 Configuration

### Switching to Production

1. Update `.env`:
```env
RELOADLY_SANDBOX=false
```

2. Use your production Reloadly credentials

3. Update operator IDs if needed in `reloadly_service.py`

### Finding Operator IDs

To find the correct operator IDs for your carriers, call the debug endpoint:

```bash
curl http://localhost:8000/api/operators
```

Then update `carrier_operator_ids` in `reloadly_service.py`.

## 🎨 UI Customization

The app uses Tailwind CSS with custom colors for each carrier:

- **Telcel**: `#0033A0` (Blue)
- **AT&T**: `#00A8E0` (Light Blue)
- **Movistar**: `#019DF4` (Cyan)
- **Bait**: `#FF6B00` (Orange)

Modify `tailwind.config.js` and carrier configurations in `App.jsx` to customize.

## 📝 License

MIT License - feel free to use for personal or commercial projects.

---

Made with ❤️ for Mexico 🇲🇽
