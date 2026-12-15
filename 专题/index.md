---
title: 专题阅读
hide:
  - navigation
---

<span class="eyebrow topic-paths">LEARNING PATHS</span>

# 专题阅读

按学习顺序选读笔记，从模型推理与训练，到智能体开发和 Java 后端。

<nav class="topic-jump" aria-label="专题导航" markdown="1">

[推理](#qwen) [训练](#training) [智能体](#agent) [RAG](#rag) [Java](#java)

</nav>

## Model { #model }

### 推理 { #qwen }

**适合**：希望系统了解 Qwen 的使用方式，并阅读本地推理部署与参数实验记录。部署部分需要 Python 与命令行基础。

1. [Qwen3 学习路线](../文章/LLM/Qwen/1.1_Qwen3%20学习路线.md)
2. [Qwen 系列模型](../文章/LLM/Qwen/1.2_Qwen%20系列模型.md) → [快速上手](../文章/LLM/Qwen/1.3_Qwen3%20快速上手.md)
3. [参数汇总](../文章/LLM/Qwen/1.4_Qwen3%20参数汇总.md) → [输出格式控制](../文章/LLM/Qwen/1.5_输出格式控制.md)
4. [vLLM 安装与运行](../文章/LLM/Qwen/2.1_vLLM安装与运行.md)
5. [采样温度实验](../文章/LLM/Qwen/实验/1.1_采样温度实验.md) → [格式控制实验](../文章/LLM/Qwen/实验/1.3_格式控制实验.md)
6. [并发与吞吐](../文章/LLM/Qwen/实验/2.2_vLLM并发吞吐实验.md) → [长上下文性能](../文章/LLM/Qwen/实验/2.3_vLLM长上下文性能实验.md)

### 训练 { #training }

先了解模型如何从数据中学习，再对比 GPT 和 BERT 的预训练任务，最后看如何用微调适配具体任务。

1. **训练基础**：[语言模型与预训练](../文章/LLM/深度学习/1.1_大模型基础.md)
2. **预训练方法**：[GPT 的训练过程](../文章/LLM/深度学习/1.2d_GPT详细介绍.md) → [BERT 的预训练任务](../文章/LLM/深度学习/1.2b_BERT详细介绍.md)
3. **微调**：[全量微调与参数高效微调](../文章/LLM/微调/微调.md)

## Agent { #agents }

### 智能体与工具调用 { #agent }

**适合**：掌握基本模型调用，准备了解工具调用、工作流和智能体。

1. **核心概念**：[为什么需要 Agent](../文章/LLM/Agent/Agent.md) → [Function Call](../文章/LLM/Agent/FunctionCall.md)
2. **开发框架**：[LangChain](../文章/LLM/Agent/3.1_LangChain框架介绍.md) → [LangGraph](../文章/LLM/Agent/Langgraph/LangGraph.md)
3. **协议与评估**：[MCP](../文章/LLM/Agent/MCP.md) → [A2A](../文章/LLM/Agent/A2A.md) → [Agent 评估](../文章/LLM/Agent/Agent%20评估.md)
4. **实践阅读**：[企业员工手册问答系统](../文章/LLM/Agent/3.3_企业员工手册问答系统.md)

### RAG 与知识检索 { #rag }

**适合**：了解大模型基本使用，希望理解知识库问答的数据处理链路。

1. [建立整体认识：RAG](../文章/LLM/Rag/RAG.md)
2. [读取文档](../文章/LLM/Rag/文档读取.md)
3. [设计文档分块](../文章/LLM/Rag/文档分块.md)
4. [文档向量化](../文章/LLM/Rag/文档向量化.md)
5. [评估 RAG 效果](../文章/LLM/Rag/RAG%20评估/Rag%20评估.md)

## Archive { #archive }

### Java 后端 { #java }

**适合**：复习 Java 基础，逐步理解并发、内存和常见框架。建议具备基本编程经验。

1. **语言与集合**：[Java 的特性](../文章/Java/Java%20基础/Java%20的特性.md) → [List](../文章/Java/集合/List.md) → [HashMap 线程安全吗？](../文章/Java/集合/HashMap%20线程安全吗？.md)
2. **并发与内存**：[线程创建](../文章/Java/多线程/线程创建.md) → [线程状态](../文章/Java/多线程/线程状态.md) → [JVM 内存结构](../文章/Java/JVM/JVM%20内存结构.md)
3. **框架与数据**：[Spring IoC](../文章/Java/框架/spring/Ioc%20的实现.md) → [数据库索引](../文章/数据库/Mysql/索引.md) → [数据库事务](../文章/数据库/Mysql/数据库事务.md)

---

需要查找单个问题？[返回笔记库](../文章/index.md)。
