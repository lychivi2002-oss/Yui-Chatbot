import os
import time
import logging
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_community.vectorstores import Chroma
from langchain_text_splitters import RecursiveCharacterTextSplitter

logger = logging.getLogger(__name__)

class KnowledgeBase:
    def __init__(self, api_key, persist_dir="./data/yui_memory"):
        if not api_key:
            raise ValueError("❌ API Key không hợp lệ")
            
        # 1. Cấu hình Embeddings (Bộ mã hóa ngôn ngữ)
        self.embeddings = GoogleGenerativeAIEmbeddings(
            model="models/text-embedding-004",
            google_api_key=api_key
        )

        # 2. Kết nối Vector DB (Kho chứa ký ức dài hạn)
        self.vector_db = Chroma(
            persist_directory=persist_dir,
            embedding_function=self.embeddings,
            collection_name="yui_memory"
        )
        logger.info(f"KnowledgeBase đã kết nối tới: {persist_dir}")

    # --- CHỨC NĂNG 1: NẠP KIẾN THỨC (Từ knowledge.txt) ---
    def ingest_static_knowledge(self, file_path="knowledge.txt"):
        """Đọc file knowledge.txt và nạp vào não nếu chưa có."""
        if not os.path.exists(file_path):
            logger.warning(f"⚠️ Không tìm thấy file tri thức: '{file_path}'")
            return False
            
        if self.vector_db._collection.count() > 0:
            return True 

        logger.info("📚 Đang nạp kiến thức mới từ knowledge.txt...")
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                raw_text = f.read().strip()

            if not raw_text: return False

            # Cắt nhỏ văn bản (Chunking)
            text_splitter = RecursiveCharacterTextSplitter(
                chunk_size=1000, chunk_overlap=200, separators=["\n\n", "\n", ".", "!"]
            )
            docs = text_splitter.create_documents([raw_text])

            # Gán nhãn metadata
            current_time = time.time()
            for doc in docs:
                doc.metadata = {
                    "source": "knowledge", # Đánh dấu đây là kiến thức sách vở
                    "timestamp": current_time,
                    "state": "active"
                }

            self.vector_db.add_documents(docs)
            logger.info(f"🎉 Đã học xong {len(docs)} mảnh kiến thức!")
            return True
        except Exception as e:
            logger.error(f"❌ Lỗi nạp kiến thức: {e}")
            return False
        
    def add_to_memory (self,text):
        """Lưu một đoạn thông tin mới vào bộ nhớ dài hạn."""
        try:
            current_time = time.time()
            #Tạo document
            text_splitter = RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=50)
            docs = text_splitter.create_documents([text])

            for doc in docs:
                doc.metadata = {
                    "source": "user_learned", # Đánh dấu là học từ User
                    "timestamp": current_time,
                    "state": "active"
                }
            self.vector_db.add_documents(docs)
            logger.info(f"🧠 Đã ghi nhớ thông tin mới: '{text[:30]}...'")
            return True
        except Exception as e:
            logger.error(f"❌ Lỗi khi học cái mới: {e}")
            return False    
          
    # --- CHỨC NĂNG 2: TRUY VẤN KÝ ỨC (Recall) ---
    def recall(self, query, k=3):
        """Tìm kiếm ký ức hoặc kiến thức liên quan đến câu hỏi."""
        if not self.vector_db:
            return []
            
        results = self.vector_db.similarity_search(query, k=k)
        if not results:
            return []
            
        # Ghép các mảnh ký ức lại thành văn bản
        return [doc.page_content for doc in results]

    # --- CHỨC NĂNG 3: CƠ CHẾ QUÊN (Decay) ---
    def check_memory_decay(self, ttl_days=30): 
        """Quét DB và xóa/làm mờ ký ức cũ."""
        try:
            # Lấy tất cả metadata để kiểm tra
            all_docs = self.vector_db.get(include=["metadatas"])
            
            ids_to_delete = []
            ids_to_update = []
            metadatas_to_update = []
            
            current_time = time.time()
            ttl_seconds = ttl_days * 86400 # Dùng tham số ttl_days truyền vào

            if not all_docs['ids']: return 0,0

            for doc_id, meta in zip(all_docs['ids'], all_docs['metadatas']):
                if not meta: continue
                
                # KHÔNG BAO GIỜ XÓA KNOWLEDGE (Kiến thức sách vở là vĩnh cửu)
                if meta.get("source") == "knowledge":
                    continue

                age = current_time - meta.get("timestamp", 0)

                # Logic xóa hẳn
                if age > ttl_seconds:
                    ids_to_delete.append(doc_id)

                # Logic làm mờ (Fading)
                elif age > (ttl_seconds * 0.7) and meta.get("state") != "fading":
                    meta["state"] = "fading"
                    ids_to_update.append(doc_id)
                    metadatas_to_update.append(meta)

            # Thực thi hành động
            if ids_to_delete:
                self.vector_db.delete(ids=ids_to_delete)
                logger.info(f"🗑️ Đã quên vĩnh viễn {len(ids_to_delete)} ký ức cũ.")

            if ids_to_update:
                self.vector_db._collection.update(ids=ids_to_update, metadatas=metadatas_to_update)
                logger.info(f"im Đã làm mờ {len(ids_to_update)} ký ức.")

            return len(ids_to_delete), len(ids_to_update)

        except Exception as e:
            logger.error(f"❌ Memory Maintenance Error: {e}")
            return 0,0