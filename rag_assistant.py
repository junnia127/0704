"""
RAG（检索增强生成）完整案例
支持多种文件格式：docx、txt、pdf
流程：
1. 加载文档 → 2. 分割文本 → 3. 向量化存储 → 4. 检索 → 5. LLM增强回答
"""

import warnings
from pathlib import Path
from typing import List
warnings.filterwarnings("ignore", category=DeprecationWarning)
from langchain_community.document_loaders import TextLoader, PyPDFLoader, Docx2txtLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import Chroma
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_core.embeddings import Embeddings
import requests
import json

class TongyiEmbeddings(Embeddings):
    """
    通义千问自定义嵌入类
    直接调用 API，确保输入格式正确
    """

    def __init__(self, api_key: str, base_url: str, model: str = "text-embedding-v3"):
        self.api_key = api_key
        self.base_url = base_url.rstrip('/')
        self.model = model

    def embed_documents(self, texts: List[str]) -> List[List[float]]:
        """嵌入文档列表"""
        valid_texts = [t for t in texts if t and t.strip()]
        if not valid_texts:
            return []

        url = f"{self.base_url}/embeddings"
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        data = {
            "model": self.model,
            "input": valid_texts
        }

        try:
            response = requests.post(url, headers=headers, json=data, timeout=60)
            response.raise_for_status()
            result = response.json()

            embeddings = []
            for item in result.get("data", []):
                embeddings.append(item.get("embedding", []))
            return embeddings

        except Exception as e:
            print(f"嵌入API调用失败: {e}")
            if hasattr(response, 'text'):
                print(f"   响应: {response.text[:200]}")
            raise

    def embed_query(self, text: str) -> List[float]:
        """嵌入单个查询"""
        result = self.embed_documents([text])
        return result[0] if result else []

API_KEY = "sk-2d647075281343b4aef0ac69a87a1cb3"
BASE_URL = "https://dashscope.aliyuncs.com/compatible-mode/v1"
MODEL = "qwen3.7-plus"

DOCUMENTS_DIR = Path(__file__).parent / "documents"
VECTOR_DB_DIR = Path(__file__).parent / "chroma_db"
VECTOR_DB_DIR.mkdir(exist_ok=True)

llm = ChatOpenAI(
    api_key=API_KEY,
    base_url=BASE_URL,
    model=MODEL,
    temperature=0.3
)

embeddings = TongyiEmbeddings(
    api_key=API_KEY,
    base_url=BASE_URL,
    model="text-embedding-v3"
)

def load_documents(directory_path):
    """
    加载指定目录下的所有文档（支持 .txt, .docx, .pdf）
    """
    docs_dir = Path(directory_path)
    all_documents = []

    print("开始加载文档...")
    print("-" * 40)

    for file_path in docs_dir.iterdir():
        if not file_path.is_file():
            continue

        try:
            if file_path.suffix.lower() == '.txt':
                print(f"    加载 TXT: {file_path.name}")
                loader = TextLoader(str(file_path), encoding='utf-8')
                documents = loader.load()

            elif file_path.suffix.lower() == '.docx':
                print(f"    加载 DOCX: {file_path.name}")
                loader = Docx2txtLoader(str(file_path))
                documents = loader.load()

            elif file_path.suffix.lower() == '.pdf':
                print(f"    加载 PDF: {file_path.name}")
                loader = PyPDFLoader(str(file_path))
                documents = loader.load()

            else:
                print(f"    跳过不支持的文件: {file_path.name}")
                continue

            for doc in documents:
                if doc.page_content and doc.page_content.strip():
                    doc.metadata['source'] = file_path.name
                    doc.metadata['file_type'] = file_path.suffix[1:]
                    all_documents.append(doc)

            print(f"       加载了 {len(documents)} 个文档块")

        except Exception as e:
            print(f"    加载失败 {file_path.name}: {e}")

    print("-" * 40)
    print(f" 总共加载了 {len(all_documents)} 个有效文档块")

    return all_documents

def split_documents(documents, chunk_size=500, chunk_overlap=50):
    """
    将文档分割成较小的文本块
    """
    print("\n  开始分割文本...")
    print(f"   块大小: {chunk_size} 字符")
    print(f"   重叠大小: {chunk_overlap} 字符")

    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        separators=["\n\n", "\n", "。", "！", "？", "，", " ", ""],
        length_function=len,
    )

    split_docs = text_splitter.split_documents(documents)
    valid_docs = [doc for doc in split_docs if doc.page_content and doc.page_content.strip()]

    print(f" 分割完成，共 {len(split_docs)} 个文本块，其中有效块 {len(valid_docs)} 个")

    return valid_docs

def create_vector_store(documents, persist_dir=VECTOR_DB_DIR):
    """
    将文档向量化并存储到 Chroma 向量数据库
    """
    print("\n 开始向量化并存储...")

    split_docs = split_documents(documents)

    if not split_docs:
        print(" 没有有效的文档块可以向量化")
        return None

    try:
        print("🔍 测试嵌入API连接...")
        test_texts = ["测试文本"]
        test_result = embeddings.embed_documents(test_texts)
        if not test_result:
            print(" 嵌入API测试失败")
            return None
        print(" 嵌入API连接正常")

        vector_store = Chroma.from_documents(
            documents=split_docs,
            embedding=embeddings,
            persist_directory=str(persist_dir),
            collection_name="rag_documents"
        )

        vector_store.persist()

        print(f"   向量化完成！")
        print(f"   存储位置: {persist_dir}")
        print(f"   文档数量: {len(split_docs)}")

        return vector_store

    except Exception as e:
        print(f" 向量化失败: {e}")
        print(" 提示：请检查文档内容是否为空，或API密钥是否正确")
        return None

def load_vector_store(persist_dir=VECTOR_DB_DIR):
    """加载已有的向量数据库"""
    if not persist_dir.exists():
        print(" 向量数据库不存在，请先创建")
        return None

    print(f" 加载向量数据库: {persist_dir}")

    try:
        vector_store = Chroma(
            persist_directory=str(persist_dir),
            embedding_function=embeddings,
            collection_name="rag_documents"
        )
        print(f" 加载成功")
        return vector_store
    except Exception as e:
        print(f" 加载失败: {e}")
        return None

def rag_query(vector_store, query, top_k=3):
    """RAG 检索增强生成"""
    print("\n" + "=" * 50)
    print(" RAG 检索增强生成")
    print("=" * 50)

    print(f"\n 用户问题: {query}")
    print(f"\n 正在检索相关文档 (top_k={top_k})...")

    try:
        retrieved_docs = vector_store.similarity_search(query, k=top_k)
    except Exception as e:
        print(f" 检索失败: {e}")
        return None

    if not retrieved_docs:
        print(" 没有检索到相关文档")
        return None

    print(f" 检索到 {len(retrieved_docs)} 个相关文档块：")
    for i, doc in enumerate(retrieved_docs, 1):
        source = doc.metadata.get('source', '未知来源')
        preview = doc.page_content[:80] + "..." if len(doc.page_content) > 80 else doc.page_content
        print(f"   {i}. 来源: {source}")
        print(f"      内容预览: {preview}")

    context = "\n\n".join([doc.page_content for doc in retrieved_docs])

    prompt_template = ChatPromptTemplate.from_messages([
        ("system", """你是一个知识渊博的助手。请根据以下提供的上下文信息回答用户的问题。
如果上下文信息不足以回答问题，请诚实地告诉用户，不要编造信息。

上下文信息：
{context}

回答要求：
1. 基于上下文信息回答
2. 如果引用上下文，请注明来源
3. 回答要清晰、准确、有条理
"""),
        ("human", "{query}")
    ])

    print(f"\n 正在生成增强回答...")

    chain = prompt_template | llm | StrOutputParser()
    try:
        response = chain.invoke({"context": context, "query": query})
    except Exception as e:
        print(f" 生成回答失败: {e}")
        return None

    print("\n" + "-" * 40)
    print(" 增强回答:")
    print("-" * 40)
    print(response)

    return {
        "query": query,
        "response": response,
        "retrieved_docs": retrieved_docs,
        "context": context
    }

def interactive_rag(vector_store):
    """交互式RAG对话模式"""
    print("\n" + "=" * 50)
    print(" RAG 智能问答系统")
    print("=" * 50)
    print(" 提示:")
    print("   - 输入问题，系统会从文档中检索相关知识")
    print("   - 输入 'quit' 退出")
    print("   - 输入 'info' 查看向量数据库信息")
    print("=" * 50)

    while True:
        try:
            query = input("\n 请输入问题: ").strip()
        except (KeyboardInterrupt, EOFError):
            print("\n 再见！")
            break

        if not query:
            continue

        if query.lower() == 'quit':
            print(" 再见！")
            break

        if query.lower() == 'info':
            print(f"\n 向量数据库信息:")
            print(f"   存储位置: {VECTOR_DB_DIR}")
            try:
                print(f"   文档数量: {vector_store._collection.count()}")
            except:
                print("   文档数量: 无法获取")
            continue

        rag_query(vector_store, query)

def main():
    """主程序：自动完成 RAG 全流程"""
    print("=" * 60)
    print("       RAG 检索增强生成系统")
    print("      支持: TXT / DOCX / PDF")
    print("=" * 60)

    if not DOCUMENTS_DIR.exists():
        print(f" 文档目录不存在: {DOCUMENTS_DIR}")
        return

    files = list(DOCUMENTS_DIR.iterdir())
    if not files:
        print(f" 文档目录为空: {DOCUMENTS_DIR}")
        return

    print(f"\n 文档目录: {DOCUMENTS_DIR}")
    print(f" 向量数据库: {VECTOR_DB_DIR}")

    if VECTOR_DB_DIR.exists() and list(VECTOR_DB_DIR.iterdir()):
        print("\n 检测到已有的向量数据库")
        user_choice = input("是否重新构建？(y/n): ").strip().lower()

        if user_choice == 'y':
            documents = load_documents(DOCUMENTS_DIR)
            if not documents:
                return
            vector_store = create_vector_store(documents)
            if vector_store is None:
                return
        else:
            vector_store = load_vector_store()
            if vector_store is None:
                return
    else:
        documents = load_documents(DOCUMENTS_DIR)
        if not documents:
            return
        vector_store = create_vector_store(documents)
        if vector_store is None:
            return

    interactive_rag(vector_store)

def quick_test():
    """快速测试：演示 RAG 完整流程"""
    print("=" * 60)
    print("       RAG 快速测试")
    print("=" * 60)

    if not DOCUMENTS_DIR.exists():
        print(f" 文档目录不存在: {DOCUMENTS_DIR}")
        return

    files = list(DOCUMENTS_DIR.iterdir())
    if not files:
        print(f" 文档目录为空: {DOCUMENTS_DIR}")
        return

    documents = load_documents(DOCUMENTS_DIR)
    if not documents:
        print(" 没有加载到任何有效文档")
        return

    vector_store = create_vector_store(documents)
    if vector_store is None:
        print(" 向量化失败，请检查文档内容和API配置")
        return

    test_queries = [
        "什么是人工智能？",
        "Python有什么特点？",
        "LangChain是什么框架？"
    ]

    for query in test_queries:
        result = rag_query(vector_store, query)
        if result is None:
            print(f"️ 查询 '{query}' 失败")
        print("\n" + "-" * 40)

    print("\n 快速测试完成！")

if __name__ == "__main__":
    print("\n请选择启动模式：")
    print("  1. 交互模式（手动对话）")
    print("  2. 快速测试（自动演示）")
    choice = input("请输入选择（1/2）：").strip()

    if choice == "2":
        quick_test()
    else:
        main()