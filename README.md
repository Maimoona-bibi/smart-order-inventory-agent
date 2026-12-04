
# 📦 Smart Order & Inventory Agent

An Agentic AI-based system that helps small businesses manage customer orders, check inventory, calculate invoices, verify orders, and handle owner approvals.

Built using Python, LangGraph, Groq LLM, Streamlit, and SQLite.

## 🚀 Project Overview

The Smart Order & Inventory Agent is designed to simplify order and inventory management for small businesses.

The system uses three specialized AI agents coordinated through a LangGraph workflow. It can understand customer requests written in natural language, extract order details, check product availability, calculate invoices, and verify order information.

Before an order is finalized, the system pauses and requests the owner's approval or rejection.

## ✨ Key Features

- Natural-language customer order processing using a Groq LLM.
- AI-powered order information extraction.
- Automated inventory and stock availability checking.
- Invoice calculation based on product prices and quantities.
- Pending order creation and database storage.
- Order verification through multiple validation checks.
- Human-in-the-Loop approval and rejection.
- Automatic inventory updates after successful approval.
- SQLite database integration.
- Interactive Streamlit application.
- Automated testing using Pytest.

## 🤖 Three Specialized Agents

### 1. Request & Planning Agent
- Understands customer order requests.
- Uses the Groq LLM to extract missing order information.
- Validates customer names, product names, and quantities.
- Prepares an order processing plan.

### 2. Inventory & Order Agent
- Checks product stock availability.
- Calculates invoice details.
- Creates pending orders.
- Saves order information in the database.

### 3. Verification Agent
- Verifies stock availability.
- Validates invoice calculations.
- Checks order creation results.
- Verifies the actual order record in the database.
- Determines whether the order can proceed to owner approval.

## 🔄 Agent Workflow

```mermaid
flowchart TD
    A[Customer Order Request] --> B[Request & Planning Agent]
    B -->|Valid Request| C[Inventory & Order Agent]
    B -->|Invalid Request| X[End]

    C -->|Order Created| D[Verification Agent]
    C -->|Processing Error| X

    D -->|Verification Passed| E[Owner Approval]
    D -->|Verification Failed| X

    E --> F{Owner Decision}
    F -->|Approve| G[Update Inventory]
    F -->|Reject| H[Reject Order]

    G --> I[End]
    H --> I
```

## 🛠️ Technologies Used

| Technology | Purpose |
|---|---|
| Python | Core development |
| LangGraph | Agent workflow orchestration |
| Groq API | LLM integration |
| Streamlit | User interface |
| SQLite | Database management |
| Pytest | Automated testing |
| python-dotenv | Environment configuration |

## 📁 Project Structure

```text
Smart_Order_Inventory_Agent/
│
├── agents/
│   ├── request_planner.py
│   ├── inventory_order.py
│   └── verification.py
│
├── app/
│   └── main.py
│
├── database/
│   ├── __init__.py
│   └── db.py
│
├── data/
│   └── (Local database files - not committed)
│
├── graph/
│   ├── __init__.py
│   ├── state.py
│   └── workflow.py
│
├── tests/
│   ├── conftest.py
│   ├── test_inventory.py
│   ├── test_invoice.py
│   ├── test_order_tools.py
│   ├── test_workflow.py
│   ├── manual_llm_workflow.py
│   └── manual_llm_approval.py
│
├── tools/
│   ├── inventory_tools.py
│   ├── invoice_tools.py
│   ├── order_tools.py
│   └── llm_client.py
│
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

## ⚙️ Installation & Setup

### Step 1: Clone the Repository

```bash
git clone https://github.com/Maimoona-bibi/smart-order-inventory-agent.git
```

### Step 2: Open the Project Directory

```bash
cd smart-order-inventory-agent
```

### Step 3: Create a Virtual Environment

```bash
python -m venv .venv
```

Activate it on Windows:

```bash
.venv\Scripts\activate
```

### Step 4: Install Dependencies

```bash
python -m pip install -r requirements.txt
```

### Step 5: Configure Environment Variables

Copy `.env.example` and create a new file named `.env` in the project root.

Add your Groq API credentials:

```env
GROQ_API_KEY=your_groq_api_key_here
GROQ_MODEL=openai/gpt-oss-120b
```

Never upload your actual `.env` file or API key to GitHub.

### Step 6: Initialize the Database

```bash
python -m database.db
```

This initializes the SQLite database and inserts sample products.

### Step 7: Run the Application

```bash
streamlit run app/main.py
```

The Streamlit application will open in your browser.

## 🧪 Testing

The project includes automated tests for inventory management, invoice calculations, order operations, and LangGraph workflows.

Run the test suite using:

```bash
python -m pytest -v
```

**Latest test result:**
- 24 tests passed.
- Execution time: 1.44 seconds.

## 🔐 Security Notes

- API keys are stored in environment variables.
- Local database files are excluded from Git.
- Python virtual environments and cache files are excluded.
- A `.env.example` file is provided for configuration reference.

## 🎯 Project Objective

The main objective of this project is to demonstrate how AI agents, workflow orchestration, database management, and human approval can work together to automate order and inventory operations for small businesses.

---

**Developed as an Academic Agentic AI Project.**
