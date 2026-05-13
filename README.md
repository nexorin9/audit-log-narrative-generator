# 日志流转审计追踪系统

将医院HIS/EMR/LIS/PACS等系统审计日志翻译成自然语言叙事报告，让非技术人员（护士长、科主任、评审专家）快速理解「谁在什么时间做了什么」。

## 功能特性

- **多格式支持**：支持 CSV、JSON（JSON Lines 和标准数组）格式的审计日志
- **自然语言叙事**：将技术日志转化为通俗易懂的叙事描述
- **交互式 CLI**：提供交互式界面查看日志详情
- **HTML 可视化报告**：生成可打印的 HTML 报告，配有时间线可视化
- **灵活的过滤功能**：支持按用户、系统、时间范围、操作类型过滤
- **统计摘要**：自动生成日志统计摘要

## 适用场景

- 信息科日常运维审计追踪
- 医务处安全审计
- 等级评审材料准备
- 异常操作溯源分析

## 技术栈

- Python 3.8+
- Click（CLI 框架）
- Rich（富文本终端输出）
- Jinja2（模板引擎）
- Pandas（数据处理）

## 安装

```bash
pip install -r requirements.txt
```

## 使用方法

### 基本用法

```bash
# 解析 CSV 日志并输出叙事
python audit-log-narrator.py narrate --input data/sample_audit_log.csv

# 解析 JSON 日志
python audit-log-narrator.py narrate --input data/sample_audit_log.json --format json

# 统计日志概要
python audit-log-narrator.py stats --input data/sample_audit_log.csv

# 导出 HTML 报告
python audit-log-narrator.py export --input data/sample_audit_log.csv --format html --output report.html
```

### 交互式模式

```bash
python audit-log-narrator.py interactive --input data/sample_audit_log.csv
```

### 过滤选项

```bash
# 按用户过滤
python audit-log-narrator.py narrate --input data/sample_audit_log.csv --user 张三

# 按系统过滤
python audit-log-narrator.py narrate --input data/sample_audit_log.csv --system HIS

# 按时间范围过滤
python audit-log-narrator.py narrate --input data/sample_audit_log.csv --start 2024-01-01 --end 2024-01-31
```

## 输入格式

### CSV 格式

```csv
timestamp,user_id,user_name,department,system,operation,resource_type,resource_id,ip_address,result
2024-01-15 08:30:15,U001,张三,门诊内科,HIS,登录,用户, U001,192.168.1.100,成功
2024-01-15 08:31:20,U001,张三,门诊内科,HIS,开立医嘱,处方,ORD001,192.168.1.100,成功
```

### JSON 格式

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

## 项目结构

```
audit-log-narrative-generator/
├── .gitignore
├── README.md
├── requirements.txt
├── audit-log-narrator.py      # 入口脚本
├── src/
│   ├── models.py               # 数据模型
│   ├── parsers/                # 日志解析器
│   ├── extractors/              # 实体提取器
│   ├── narrative/              # 叙事生成
│   ├── cli/                    # CLI 命令
│   ├── reporters/              # 报告生成
│   └── config/                 # 配置管理
├── templates/                   # Jinja2 模板
├── data/                       # 示例数据
└── tests/                      # 测试用例
```

## 许可证

MIT License

---

## 支持作者

如果您觉得这个项目对您有帮助，欢迎打赏支持！
Wechat:gdgdmp
![Buy Me a Coffee](buymeacoffee.png)

**Buy me a coffee (crypto)**

| 币种 | 地址 |
|------|------|
| BTC | `bc1qc0f5tv577z7yt59tw8sqaq3tey98xehy32frzd` |
| ETH / USDT | `0x3b7b6c47491e4778157f0756102f134d05070704` |
| SOL | `6Xuk373zc6x6XWcAAuqvbWW92zabJdCmN3CSwpsVM6sd` |
