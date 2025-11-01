# 智能邮件代理系统(开发中...)

基于AutoGen 0.7实现的智能邮件处理系统，支持意图分析、RAG检索、多代理协作和Human-in-the-Loop机制。

## 系统架构

```
Incoming Email 
     │ 
     ▼ 
邮件解析模块 
     │ 
     ▼ 
意图分析 + 规则匹配 
     │ 
     ▼ 
RAG 模块（历史邮件召回） 
     │ 
     ├─ 检索相关历史邮件 
     ├─ 检索对应历史回复 
     └─ 结合长期记忆（用户偏好、语气风格） 
     │ 
     ▼ 
回复策略生成模块（结合历史口吻、偏好） 
     │ 
     ▼ 
Human-in-the-Loop（低置信度时征询用户） 
     │ 
     ▼ 
用户交互模块（选择/修改/确认发送） 
     │ 
     ▼ 
邮件生成模块（最终邮件内容生成） 
     │ 
     ▼ 
邮件发送模块 
     │ 
     ▼ 
FAISS 更新长期记忆 & LlamaIndex 更新历史邮件 
```

## 核心功能

### 1. 邮件解析模块
- 支持IMAP协议接收邮件
- 多种编码格式支持（UTF-8、GBK等）
- 邮件内容提取和清理
- 附件处理

### 2. 意图分析 + 规则匹配
- 基于OpenAI GPT的智能意图识别
- 用户自定义规则匹配
- 支持多种邮件意图：询问、投诉、会议、紧急等
- SQLite存储规则配置

### 3. RAG模块（历史邮件召回）
- 基于LlamaIndex的历史邮件索引
- FAISS向量数据库存储
- 相似邮件检索和回复参考
- 支持内容、意图、发件人等多维度检索

### 4. 长期记忆模块
- FAISS存储用户偏好和语气风格
- 自动学习用户回复习惯
- 语气、长度、常用短语记忆
- 个性化回复生成

### 5. AutoGen多代理协作系统
- **邮件分析代理**：分析邮件复杂性和敏感性
- **策略生成代理**：基于历史和偏好生成回复策略
- **内容生成代理**：生成个性化邮件内容
- **人工审核代理**：管理需要人工干预的邮件

### 6. Human-in-the-Loop机制
- 低置信度邮件自动提交审核
- 敏感邮件人工确认
- 审核队列管理
- 批准/修改工作流

### 7. 邮件生成模块
- Jinja2模板引擎
- 多种邮件模板（正式、非正式、会议等）
- 个性化内容生成
- 模板自定义支持

### 8. 邮件发送模块
- SMTP协议发送
- 发送状态跟踪
- 批量发送支持
- 发送统计和日志

## 技术栈

- **核心框架**: AutoGen 0.7
- **AI模型**: OpenAI GPT
- **向量数据库**: FAISS
- **文档索引**: LlamaIndex
- **数据库**: SQLite
- **模板引擎**: Jinja2
- **邮件协议**: IMAP/SMTP
- **其他**: Pydantic, AsyncIO, Rich

## 安装和配置

### 1. 环境要求
- Python 3.11+
- OpenAI API Key

### 2. 安装依赖
```bash
pip install -r requirements.txt
```

### 3. 配置环境变量
复制 `.env.example` 到 `.env` 并填写配置：

```env
# 邮件配置
EMAIL_ADDRESS=your-email@example.com
EMAIL_PASSWORD=your-app-password
IMAP_SERVER=imap.example.com
IMAP_PORT=993
SMTP_SERVER=smtp.example.com
SMTP_PORT=587
SENDER_NAME=Your Name

# OpenAI配置
OPENAI_API_KEY=your-openai-api-key
OPENAI_MODEL=gpt-4
OPENAI_TEMPERATURE=0.7

# 数据库路径
SQLITE_DB_PATH=./data/email_agent.db
FAISS_INDEX_PATH=./data/faiss_index
LLAMAINDEX_STORAGE_PATH=./data/llamaindex_storage

# 系统配置
LOG_LEVEL=INFO
CONFIDENCE_THRESHOLD=0.7
HISTORICAL_EMAIL_LIMIT=50
RAG_TOP_K=5
CHECK_INTERVAL=60
```

### 4. 初始化数据目录
```bash
mkdir -p data/templates
```

## 使用方法

### 1. 交互式模式（推荐）
```bash
python main.py --mode interactive
```

可用命令：
- `start` - 启动邮件代理系统
- `status` - 显示系统状态
- `stats` - 显示统计信息
- `test` - 测试手动邮件处理
- `review` - 查看待审核邮件
- `help` - 显示帮助信息
- `quit` - 退出系统

### 2. 守护进程模式
```bash
python main.py --mode daemon
```

### 3. 测试模式
```bash
python main.py --mode test
```

## 项目结构

```
email-agent/
├── main.py                    # 主入口文件
├── config.py                  # 配置管理
├── .env.example              # 环境变量模板
├── pyproject.toml            # 项目依赖
├── README.md                 # 项目文档
└── src/
    ├── email_parser.py       # 邮件解析模块
    ├── intent_analyzer.py    # 意图分析模块
    ├── rag_module.py         # RAG检索模块
    ├── memory_module.py      # 长期记忆模块
    ├── email_generator.py    # 邮件生成模块
    ├── email_sender.py       # 邮件发送模块
    ├── email_agent_main.py   # 主程序逻辑
    └── agents/
        └── email_agents.py   # AutoGen多代理系统
```

## 核心模块详解

### EmailAgentOrchestrator（多代理协调器）
负责协调各个AI代理的工作流程：
1. 构建邮件上下文（历史邮件、用户偏好）
2. 邮件分析（复杂性、敏感性评估）
3. 策略生成（回复策略和语气选择）
4. 内容生成（个性化邮件内容）
5. 人工审核判断（低置信度或敏感邮件）

### EmailRAG（历史邮件检索）
基于LlamaIndex和FAISS实现：
- 邮件内容向量化存储
- 多维度相似性检索
- 历史回复模式学习
- 上下文感知检索

### MemoryManager（长期记忆管理）
用户偏好和习惯学习：
- 语气风格分析和存储
- 回复长度偏好学习
- 常用短语提取
- 个性化特征向量化

## 扩展和自定义

### 1. 添加自定义意图类型
在 `intent_analyzer.py` 中扩展 `EmailIntent` 枚举。

### 2. 创建自定义邮件模板
使用 `EmailGenerator.create_custom_template()` 方法。

### 3. 添加新的代理
继承 `AssistantAgent` 并在 `EmailAgentOrchestrator` 中集成。

### 4. 自定义规则匹配
通过 `IntentAnalyzer.rule_manager` 添加自定义规则。

## 监控和日志

系统提供多层次的日志和监控：
- 系统运行日志：`data/email_agent.log`
- 邮件处理日志：`data/email_processing.log`
- 发送状态跟踪：`data/email_send_log.db`
- 实时统计信息：通过CLI命令查看

## 安全考虑

1. **邮件密码安全**：使用应用专用密码，不要使用主密码
2. **API密钥保护**：确保 `.env` 文件不被提交到版本控制
3. **数据加密**：敏感数据在存储前进行加密
4. **访问控制**：限制系统文件和数据库的访问权限

## 故障排除

### 常见问题

1. **IMAP连接失败**
   - 检查邮箱设置是否启用IMAP
   - 确认服务器地址和端口正确
   - 使用应用专用密码

2. **OpenAI API调用失败**
   - 检查API密钥是否有效
   - 确认账户余额充足
   - 检查网络连接

3. **FAISS索引错误**
   - 删除现有索引文件重新初始化
   - 检查数据目录权限

4. **邮件发送失败**
   - 检查SMTP服务器配置
   - 确认发件人邮箱设置
   - 查看发送日志获取详细错误信息

## 贡献指南

欢迎提交Issue和Pull Request来改进这个项目。

## 许可证

MIT License

## 更新日志

### v1.0.0
- 初始版本发布
- 完整的邮件处理流程
- AutoGen 0.7多代理系统
- RAG历史邮件检索
- Human-in-the-Loop机制
- 长期记忆学习功能
