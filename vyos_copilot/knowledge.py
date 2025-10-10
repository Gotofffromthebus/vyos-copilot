# Файл: vyos_copilot/knowledge.py
import os
import sys
try:
    import chromadb
    from sentence_transformers import SentenceTransformer
except ImportError as e:
    sys.exit(f"[!] КРИТИЧЕСКАЯ ОШИБКА: Отсутствует библиотека для RAG: {e.name}.")

print("[Init] Загружаю локальную модель для векторизации...")
try:
    embedding_model = SentenceTransformer('all-MiniLM-L6-v2')
except Exception as e:
    # Не останавливаем весь процесс; дадим работать без RAG
    print(f"[!] ОШИБКА: Не удалось загрузить модель эмбеддингов: {e}. RAG будет отключен.")
    embedding_model = None
print("[Init] Инициализация 'Библиотекаря' RAG завершена.")

def setup_and_index_knowledge_base(collection, knowledge_dir: str):
    if collection.count() > 0:
        print(f"[RAG] База знаний '{collection.name}' уже проиндексирована ({collection.count()} документов).")
        return

    print(f"[RAG] База знаний пуста. Индексирую документы из папки '{knowledge_dir}'...")
    all_docs = []
    if not os.path.isdir(knowledge_dir):
        sys.exit(f"[!] ОШИБКА: Папка с базой знаний '{knowledge_dir}' не найдена.")
        
    for filename in os.listdir(knowledge_dir):
        if filename.endswith(".txt"):
            filepath = os.path.join(knowledge_dir, filename)
            try:
                with open(filepath, 'r', encoding='utf-8') as f:
                    chunks = [chunk for chunk in f.read().split('\n\n') if len(chunk.strip()) > 50]
                    all_docs.extend(chunks)
            except Exception as e:
                print(f"[!] Не удалось прочитать файл {filename}: {e}")
    
    if not all_docs:
        sys.exit("[!] Не найдено документов для индексации.");

    print(f"[RAG] Найдено {len(all_docs)} фрагментов. Создаю векторы (это может занять несколько минут)...")
    if embedding_model is None:
        print("[RAG] Модель эмбеддингов недоступна. Пропускаю индексацию.")
        return
    embeddings = embedding_model.encode(all_docs, show_progress_bar=True).tolist()
    
    collection.add(embeddings=embeddings, documents=all_docs, ids=[f"doc_{i}" for i in range(len(all_docs))])
    print(f"[RAG] Успешно проиндексировано {collection.count()} документов.")

def find_relevant_context(query_text: str, collection) -> str:
    print(f"\n[RAG] Ищу релевантный контекст по запросу: '{query_text}'")
    try:
        # Страхуемся от битых символов/невалидного ввода
        safe_query = " ".join((query_text or "").split())
        if embedding_model is None:
            print("[RAG] Модель эмбеддингов недоступна. Возвращаю пустой контекст.")
            return ""
        query_embedding = embedding_model.encode([safe_query]).tolist()
        results = collection.query(query_embeddings=query_embedding, n_results=2)
        context = "\n---\n".join(results.get('documents', [[""]])[0])
        print(f"[RAG] Найден релевантный контекст.")
        return context
    except Exception as e:
        print(f"[RAG] Ошибка поиска контекста: {e}. Использую пустой контекст.")
        return ""