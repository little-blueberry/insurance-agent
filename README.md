# 🛡️ Insurance-Agent (智能保险全栈客服系统)

基于 **FastAPI、React、LangGraph、LangChain 与 Milvus** 构建的企业级智能保险客服系统。本项目采用前后端分离架构，深度集成了多智能体（Multi-Agent）协作、混合检索增强生成（Hybrid RAG）以及流式对话技术，旨在提供专业、高效、准确的保险咨询体验。

---

## ✨ 核心功能 (Core Features)

- 🧠 **LangGraph 多智能体路由 (Multi-Agent Orchestration)**
  - 采用主图（Orchestrator）协调子图（Subgraphs）的架构。
  - 内置智能意图识别路由器（Router），精准将用户输入分发至：闲聊（Chitchat）、保险推荐（Recommendation）、理赔咨询（Claim）、转人工（Human Handoff）等专属工作流。
- 📚 **双路混合 RAG 检索 (Hybrid Retrieval & Rerank)**
  - **向量检索 + BM25 稀疏检索**：基于 Milvus 向量数据库，同时计算稠密向量（语义）与稀疏向量（关键词），大幅提升专业术语的召回率。
  - **Cross-Encoder 重排**：集成重排模型（Rerank），对初步召回的文档片段进行精准排序，确保喂给大模型的上下文最相关。
- 💬 **全链路流式输出 (Streaming & SSE)**
  - 基于 `astream_events` 实现大模型打字机效果。
  - 支持自定义 Transformer，在流式输出的同时实时推送文档引用（Citation）与附加信息（Additional Info）。
- 💾 **双层记忆持久化 (Dual-Layer Memory)**
  - **短期记忆**：基于 PostgreSQL 与 LangGraph Checkpointer，实现多轮对话上下文与会话状态的毫秒级恢复。
  - **长期记忆**：支持用户在历史会话中的偏好与工作流状态追溯。
- 🛡️ **高可用与防幻觉设计 (Robustness)**
  - **规则 + 大模型双保险**：简单寒暄（如“你好”、“谢谢”）使用正则规则秒级拦截并返回，节约 Token；复杂意图交给大模型处理。
  - **防滥用限制**：对闲聊节点设置最大轮次限制，超过阈值自动引导回保险业务。
  - **异常兜底**：完善的 Web 安全拦截与模型意图识别 Fallback 机制。

---

## 🏗️ 架构设计与工程实践 (Architecture & Engineering)

本项目不仅注重 AI 能力，更在底层架构上遵循了企业级的标准规范：

### 1. 系统架构背景
采用 **前后端分离** 与 **多智能体 (Multi-Agent)** 架构。后端以 FastAPI 为核心，通过 LangGraph 构建了有向循环图（StateGraph），实现了复杂业务流的自动化分拣与处理；前端通过 SSE 实时接收流式响应，提供类 ChatGPT 的丝滑体验。

### 2. 开发与部署环境
- **前端 & 基础设施部署**：基于 CentOS 7 (Linux) 虚拟机开发与测试。
- **环境隔离与运行**：核心基础设施（PostgreSQL, Milvus, MinIO, Etcd）全部运行于 **Docker & Docker Compose** 容器环境中，确保跨平台的一致性。
- **后端开发**：Windows 宿主机（通过局域网与 Linux 虚拟机中的数据库进行跨端联调）。

### 3. 核心技术实践点
- **一键式基础设施编排 (Docker Compose)**：通过 `docker-compose.yml` 统一定义并启动 Milvus 及其依赖（MinIO, Etcd）和 PostgreSQL，实现网络互通与数据卷挂载。
- **现代化配置管理 (Pydantic-Settings)**：基于 `pydantic-settings` 构建多层级配置类（`AppSettings`, `DatabaseSettings` 等），实现环境变量的类型校验与 `.env` 文件的自动加载，保障敏感信息安全隔离。
- **FastAPI 生命周期管理 (Lifespan)**：利用 `lifespan` 异步上下文管理器，在应用启动时初始化数据库连接池、RAG 管道和 Checkpointer；在关闭时自动释放连接，防止内存泄漏。
- **ORM 与异步数据库操作 (SQLAlchemy)**：使用 SQLAlchemy 2.0 异步特性（`AsyncSession`）封装 Repository 层，通过合理的条件构造与连接池配置（`pool_size`, `max_overflow`）提升数据库读写性能。

---

## 🛠️ 技术栈 (Tech Stack)

- **前端 (Frontend)**：React 18 + Vite + TypeScript + Ant Design + SSE
- **后端 (Backend)**：Python + FastAPI + Uvicorn + Pydantic
- **AI 编排**：LangChain + LangGraph + DashScope (通义千问)
- **数据库与存储**：
  - PostgreSQL 16 (业务数据 & Agent Checkpointer)
  - Milvus 2.x (向量数据库，支持稠密+稀疏混合检索)
  - MinIO (对象存储)

---

## 📂 项目结构 (Project Structure)

```text
insurance-agent/
├── agent-service/          # 后端服务 (FastAPI)
│   ├── app/
│   │   ├── agents/         # LangGraph 多智能体 (Router, Chitchat, Advisor)
│   │   ├── core/           # 核心配置、日志、Pydantic Settings
│   │   ├── infra/          # 基础设施 (Database, Checkpointer)
│   │   ├── modules/        # 业务模块 (Chat, ChatThread, Product)
│   │   ├── rag/            # RAG 管道 (Ingest, Retriever, Pipeline)
│   │   └── main.py         # 服务入口
│   ├── data/raw/           # 知识库原始 PDF 文件
│   └── scripts/            # 数据入库脚本 (ingest_rag.py)
├── frontend/               # 前端应用 (React + Vite)
│   ├── src/                # 组件与页面
│   └── ...
└── deploy/                 # 本地部署环境 (Docker Compose)
