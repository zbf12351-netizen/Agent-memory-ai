# AI Agent 智能助手系统

基于大语言模型（LLM）的个人 AI Agent 智能助手系统。

本项目基于 Ollama 本地部署大语言模型，通过 Agent 工作流、长期记忆管理、Embedding 语义检索等技术，实现具备上下文理解和用户个性化记忆能力的智能助手。

---

# 项目介绍

传统聊天机器人只能根据当前对话生成回复，无法长期记忆用户信息。

本项目设计了一套 AI Agent 记忆系统，实现：

- 用户信息自动提取
- 长期记忆存储
- 历史信息检索
- 上下文增强
- 多轮智能对话
- 用户独立记忆管理

系统通过：

```
用户输入

↓

Agent核心流程

↓

Memory系统

↓

Embedding语义检索

↓

LLM生成回复

```

实现更加个性化的智能交互。


---

# 技术栈

## 编程语言

- Python


## 大语言模型

- Ollama
- Qwen2.5-7B


## Embedding模型

- nomic-embed-text


## AI技术

- LLM
- Prompt Engineering
- Embedding
- Semantic Retrieval
- Cosine Similarity


## 后端

- Flask


## 数据存储

- JSON


---

# 模型说明


## 1. Qwen2.5-7B

类型：

```
Large Language Model
```

运行方式：

```
Ollama
```


用途：

- 用户对话
- Agent推理
- 信息提取
- 回复生成
- 任务处理


---

## 2. nomic-embed-text

类型：

```
Embedding Model
```


运行方式：

```
Ollama
```


用途：

- 文本向量化
- 用户记忆表示
- 语义相似度计算
- 历史信息检索


---

# 系统架构


```
                    用户输入

                       |

                       v

                  Agent核心

                       |

        +--------------+--------------+

        |                             |

        v                             v


   Memory系统                     LLM模型


        |                         Qwen2.5-7B

        |

 +--------------+

 |Memory Judge  |

 +--------------+

        |

        v

 +--------------+

 |Memory Extract|

 +--------------+

        |

        v

 +--------------+

 |Memory Update |

 +--------------+

        |

        v

 +--------------+

 |Memory Retrieve|

 +--------------+

        |

        v

 Embedding向量检索

 nomic-embed-text


        |

        v


 Cosine Similarity


        |

        v


 返回相关历史记忆


        |

        v


 增强Prompt


        |

        v


 Qwen2.5生成回答

```


---

# 核心功能


## 1. 智能对话

支持：

- 多轮上下文对话
- 用户问题理解
- 自动生成回答


示例：

```
用户：
你好


Agent：
你好，有什么可以帮助你的？
```


---

## 2. 长期记忆系统


支持保存用户重要信息：

例如：

```
用户：
我叫张五，是Python开发工程师


系统：

{
"name":"张五",
"job":"Python开发工程师"
}

```


支持：

- 新增记忆
- 更新记忆
- 合并信息
- 历史记录保存


---

# Memory模块设计


## MemoryExtractor

功能：

从用户输入中提取结构化信息。


例如：

输入：

```
我喜欢篮球
```


输出：

```json
{
"hobby":"篮球"
}
```


---


## MemoryJudge

功能：

判断当前信息是否需要保存。


例如：

普通聊天：

```
今天很开心
```

结果：

```
无需保存
```


重要信息：

```
我是Python开发
```

结果：

```
保存
```


---


## MemoryUpdate

功能：

管理记忆更新策略。


支持：

- replace
- merge


例如：

旧：

```json
{
"skill":["Python"]
}
```


新：

```
我还会Docker
```


更新：

```json
{
"skill":
[
"Python",
"Docker"
]
}
```


---


## MemoryRetrieval

功能：

根据用户问题检索相关历史记忆。


流程：

```
用户问题

↓

Embedding向量化

↓

Cosine Similarity

↓

匹配历史记忆

↓

增强上下文

↓

LLM回答

```


---

# 项目结构


```
agent-demo

│
├── main.py

│
├── memory

│   ├── memory_extract.py

│   ├── memory_judge.py

│   ├── memory_update.py

│   ├── memory_retrieval.py

│   └── memory_long.py

│
├── tools

│
├── requirements.txt

│
├── README.md

│
└── .gitignore

```


---

# 环境要求


```
Python >= 3.10

推荐：
Python 3.11
```


---

# 安装部署


## 1. 创建环境


```bash
conda create -n agent python=3.11

conda activate agent
```


---

## 2. 安装依赖


```bash
pip install -r requirements.txt
```


---

# 模型安装


## 安装 Ollama

官网：

https://ollama.com


检查：

```bash
ollama --version
```


---

## 下载 Qwen2.5-7B


```bash
ollama pull qwen2.5:7b
```


测试：

```bash
ollama run qwen2.5:7b
```


---

## 下载 Embedding模型


```bash
ollama pull nomic-embed-text
```


测试：

```bash
ollama run nomic-embed-text
```


---

# 启动项目


运行：

```bash
python main.py
```


示例：

```
==============================
       AI Agent启动
==============================


你：
我叫张五


Agent：
已记录你的姓名。


你：
我是谁？


Agent：
你的名字是张五。
```


---

# requirements


```
ollama

flask
flask-cors

numpy
scikit-learn

python-dotenv

requests
tqdm

```


---

# 后续优化方向


- [ ] 接入向量数据库（FAISS / Chroma）
- [ ] 增加更多Agent工具
- [ ] 增加Web聊天界面
- [ ] 增加知识库RAG能力
- [ ] 支持多Agent协作


---

# 作者

Shappy

GitHub:

https://github.com/zbf12351-netizen
