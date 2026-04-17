## Demo Development Plan

---

# 1. Project Overview

This project builds a **Self-Healing IT Operation Virtual Organization** based on:

- Feishu Bitable (Multi-dimensional table) as the data layer
- Large Language Model Agents as virtual employees
- Python backend for orchestration
- Automated monitoring and decision-making workflow

The system simulates an IT operations department that:
- Proactively monitors assets
- Automatically creates maintenance tickets
- Generates procurement suggestions
- Attempts self-healing before escalation

Goal:  
Build a runnable demo that demonstrates full automation loop.

---

# 2. System Architecture

## 2.1 Architecture Overview

Main Scheduler
├── Monitor Agent
├── Dispatcher Agent
├── Procurement Agent
└── Feishu API Module

## 2.2 Responsibilities

| Module | Responsibility |
|--------|---------------|
| main.py | Task scheduling and orchestration |
| monitor.py | Detect abnormal devices and calculate risk |
| dispatcher.py | Create maintenance tickets |
| procurement.py | Generate purchase suggestions |
| feishu_api.py | Read/write Feishu Bitable |
| config.py | Store API keys and configuration |

---

# 3. Project Structure

project_root/
│
├── main.py
├── config.py
├── requirements.txt
│
├── agents/
│   ├── monitor.py
│   ├── dispatcher.py
│   └── procurement.py
│
├── services/
│   └── feishu_api.py
│
├── utils/
│   └── risk_model.py
│
├── docs/
│   └── plan.md
│
└── logs/

---

# 4. Data Model (Feishu Bitable Design)

## 4.1 Assets Table

| Field | Type |
|-------|------|
| asset_id | Text |
| type | Single Select |
| department | Single Select |
| cpu_usage | Number |
| memory_usage | Number |
| warranty_expiry | Date |
| status | Single Select |
| risk_score | Number |
| last_checked_time | DateTime |

---

## 4.2 Inventory Table

| Field | Type |
|-------|------|
| item_name | Text |
| current_stock | Number |
| safe_threshold | Number |
| avg_price | Number |
| lowest_price | Number |
| supplier | Text |

---

## 4.3 Tickets Table

| Field | Type |
|-------|------|
| ticket_id | Text |
| asset_id | Text |
| issue | Text |
| priority | Single Select |
| status | Single Select |
| created_time | DateTime |
| assigned_to | Text |

---

## 4.4 Purchase Suggestions Table

| Field | Type |
|-------|------|
| item_name | Text |
| suggested_quantity | Number |
| price_analysis | Text |
| supplier | Text |
| created_time | DateTime |

---

# 5. Functional Definition

---

# 5.1 Monitor Agent

### Purpose
Proactively detect abnormal assets.

### Input
- Assets table records

### Processing
- Calculate risk score
- Attempt simulated self-healing
- Update status if still abnormal

### Risk Formula Example

risk_score =
0.4 * cpu_usage +
0.3 * memory_usage +
0.3 * warranty_risk

### Output
- Updated risk_score
- Updated asset status
- Log self-healing attempt

---

# 5.2 Dispatcher Agent

### Purpose
Create maintenance tickets for abnormal assets.

### Input
- Assets with status = "Abnormal"

### Processing
- Determine priority
- Generate issue description (optional via LLM)
- Create ticket

### Output
- New ticket record
- Asset status updated to "Pending Repair"

---

# 5.3 Procurement Agent

### Purpose
Predict and prevent inventory shortages.

### Input
- Inventory table

### Processing
- If current_stock < safe_threshold
- Calculate suggested purchase quantity
- Compare historical price

### Output
- Create purchase suggestion record

---

# 6. Self-Healing Mechanism

Self-healing logic:

1. Detect abnormal CPU usage
2. Simulate restart or memory cleanup
3. Re-check usage
4. If resolved → mark as "Recovered"
5. If not resolved → escalate to Dispatcher

This prevents unnecessary tickets.

---

# 7. Main Scheduler Logic

while True:
monitor.run()
dispatcher.run()
procurement.run()
sleep(interval)

Default interval: 300 seconds

---

# 8. LLM Integration (Optional Enhancement)

LLM can be used for:

- Generating ticket descriptions
- Writing maintenance reports
- Generating asset health summaries
- Price analysis explanations

LLM should NOT handle business logic.
Business rules remain deterministic.

---

# 9. Input / Output Definition

## System Input

- Feishu Bitable data
- API credentials
- Configuration parameters

## System Output

- Updated Bitable records
- Generated tickets
- Generated purchase suggestions
- Console logs
- Optional system health report

---

# 10. Exception Handling Strategy

## 10.1 API Failure

- Retry up to 3 times
- Log error
- Continue next module

## 10.2 Missing Field

- Skip record
- Log warning

## 10.3 Invalid Data

- Validate numeric fields
- Default fallback value = 0

## 10.4 Infinite Loop Protection

- Timeout guard
- Maximum execution duration per cycle

---

# 11. Logging Strategy

- All actions logged to /logs/system.log
- Log types:
  - INFO
  - WARNING
  - ERROR
  - SELF_HEAL

---

# 12. MVP Scope

Must include:

- 3 working agents
- Risk scoring
- Self-healing simulation
- Ticket creation
- Procurement suggestion
- End-to-end automation

---

# 13. Future Extension

- Multi-agent conflict resolution
- Reinforcement learning tuning
- KPI scoring system
- Role-based permission simulation
- Real-time dashboard

---

# 14. Demo Scenario

1. Pre-fill abnormal asset data
2. Run system
3. Show:
   - Risk score updated
   - Self-healing attempt
   - Ticket created
   - Purchase suggestion generated
4. Show updated tables

---

# 15. Success Criteria

The demo is successful if:

- No manual intervention required
- All abnormal states handled automatically
- System produces deterministic results
- All actions recorded in Feishu tables

---

End of Plan