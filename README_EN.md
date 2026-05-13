# Audit Log Narrative Generator

Translates hospital HIS/EMR/LIS/PACS system audit logs into natural language narrative reports, enabling non-technical users (head nurses, department directors, review experts) to quickly understand "who did what at what time."

## Features

- **Multi-format Support**: Supports CSV and JSON (JSON Lines and standard array) audit logs
- **Natural Language Narratives**: Converts technical logs into easy-to-understand narrative descriptions
- **Interactive CLI**: Provides an interactive interface to view log details
- **HTML Visual Reports**: Generates printable HTML reports with timeline visualization
- **Flexible Filtering**: Filter by user, system, time range, and operation type
- **Statistical Summary**: Automatically generates log statistics summary

## Use Cases

- IT department daily operations and audit tracking
- Medical affairs department security audits
- Hospital accreditation document preparation
- Anomalous operation tracing and analysis

## Tech Stack

- Python 3.8+
- Click (CLI framework)
- Rich (rich text terminal output)
- Jinja2 (template engine)
- Pandas (data processing)

## Installation

```bash
pip install -r requirements.txt
```

## Usage

### Basic Usage

```bash
# Parse CSV log and output narrative
python audit-log-narrator.py narrate --input data/sample_audit_log.csv

# Parse JSON log
python audit-log-narrator.py narrate --input data/sample_audit_log.json --format json

# Show log statistics
python audit-log-narrator.py stats --input data/sample_audit_log.csv

# Export HTML report
python audit-log-narrator.py export --input data/sample_audit_log.csv --format html --output report.html
```

### Interactive Mode

```bash
python audit-log-narrator.py interactive --input data/sample_audit_log.csv
```

### Filter Options

```bash
# Filter by user
python audit-log-narrator.py narrate --input data/sample_audit_log.csv --user 张三

# Filter by system
python audit-log-narrator.py narrate --input data/sample_audit_log.csv --system HIS

# Filter by time range
python audit-log-narrator.py narrate --input data/sample_audit_log.csv --start 2024-01-01 --end 2024-01-31
```

## Input Format

### CSV Format

```csv
timestamp,user_id,user_name,department,system,operation,resource_type,resource_id,ip_address,result
2024-01-15 08:30:15,U001,张三,门诊内科,HIS,登录,用户, U001,192.168.1.100,成功
2024-01-15 08:31:20,U001,张三,门诊内科,HIS,开立医嘱,处方,ORD001,192.168.1.100,成功
```

### JSON Format

```json
[
  {
    "timestamp": "2024-01-15 08:30:15",
    "user_id": "U001",
    "user_name": "张三",
    "department": "门诊内科",
    "system": "HIS",
    "operation": "登录",
    "resource_type": "用户",
    "resource_id": "U001",
    "ip_address": "192.168.1.100",
    "result": "成功"
  }
]
```

## Project Structure

```
audit-log-narrative-generator/
├── .gitignore
├── README.md
├── requirements.txt
├── audit-log-narrator.py      # Entry script
├── src/
│   ├── models.py               # Data models
│   ├── parsers/                # Log parsers
│   ├── extractors/              # Entity extractors
│   ├── narrative/              # Narrative generation
│   ├── cli/                    # CLI commands
│   ├── reporters/              # Report generation
│   └── config/                 # Configuration management
├── templates/                   # Jinja2 templates
├── data/                       # Sample data
└── tests/                      # Test cases
```

## License

MIT License