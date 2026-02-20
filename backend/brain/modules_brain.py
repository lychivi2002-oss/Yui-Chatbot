import os
import time
import logging
import datetime
import asyncio
import ollama
import re
import json
from dotenv import load_dotenv

# Thư viện Langchain & GEMINI
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import PromptTemplate
from langchain_ollama import ChatOllama

# Emotion & Function
from .emotion import CORE_PROMPT, SAFETY_PROTOCOL, DEEP_THOUGHT_TEMPLATE, JOURNAL_PROMPT_TEMPLATE, RERANK_PROMPT_TEMPLATE, EMOTION_SET 
from .emotion import system_instruction, get_dynamic_prompt, get_reflex_prompt, calculate_mood_delta, FORMAT_INSTRUCTION
from .router import YuiRouter
from .function import MemoryHandler, MoodManager
from .Senses import Senses
from .knowledge import KnowledgeBase

#---CẤU HÌNH LOGGING---
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class YuiBrain:
    def __init__(self):
        load_dotenv()
        self.api_key = os.getenv("GOOGLE_API_KEY")
        if not self.api_key:
            raise ValueError("Missing API key")
        
        # --- CẤU HÌNH MODEL (LLM) ---
        # 1. Model 1
        ollama_url = os.getenv("OLLAMA_BASE_URL", "http://127.0.0.1:11434")
        self.local_llm = ChatOllama(model="yui", base_url=ollama_url)
        # 1. Model 2
        self.router = YuiRouter(local_llm=self.local_llm)
        self.llm = ChatGoogleGenerativeAI(model="gemini-2.0-flash", temperature=0.9, google_api_key=self.api_key, max_output_tokens=2048)

        # 2. Components
        self.senses = Senses()
        self.cortex = KnowledgeBase(self.api_key)
        self.mood_manager = MoodManager()      
        
        self.episodic_memory = MemoryHandler(llm_model=self.llm, db_path="data/yui_memory.db")
        
        self.cortex.ingest_static_knowledge("knowledge.txt")
    
    def check_memory_decay(self):       
        deleted, faded = self.cortex.check_memory_decay(ttl_days=30)

        if deleted > 0 or faded > 0:
            logger.info(f"⏳ [Memory Report] Quên vĩnh viễn: {deleted} | Đang phai nhạt: {faded}")
    
    def learn_knowledge(self, text):
        try:
            if hasattr(self, 'cortex') and text:
                self.cortex.add_to_memory(text)
                print(f"📚 [Learning] Yui đã học thêm: {text}")
        except Exception as e:
            print(f"❌ Lỗi khi Yui cố gắng học: {e}")
            
    async def _reflex_action(self, text, mood_info, history):
        recent_history = history[-2:] if isinstance(history, list) else str(history)[-150:]
        try:
            system_msg = get_reflex_prompt(mood_info)
            response = await asyncio.to_thread(
                ollama.chat,
                model="yui",
                messages=[
                    {'role': 'system', 'content': system_msg}, 
                    {'role': 'user', 'content': f"History: {recent_history}\nUser: {text}"}
                ],
                options={
                    'temperature': 0.8,
                    'num_predict': 120,
                    'stop': ["User:", "System:"]
                } 
            )
            reply = response['message']['content'].strip()
            target_tag = mood_info.get('mood_tag', 'Neutral')
            if not reply.startswith("[Emotion:"):
                reply = re.sub(r'^\[.*?\]', '', reply).strip()
                reply = f"[Emotion: {target_tag}] {reply}"
            return reply
        except Exception as e:
            logger.error(f"Reflex Error: {e}")
            return f"[Emotion: Neutral]...Tự nhiên tớ thấy hơi chóng mặt."
        
    async def _deep_thought_action(self, text, mood, history, knowledge, live_context):
        try:
            full_template = DEEP_THOUGHT_TEMPLATE + "\n" + FORMAT_INSTRUCTION
            prompt_template = PromptTemplate.from_template(full_template)
            final_prompt = prompt_template.format(
                core_prompt=CORE_PROMPT,
                safety_protocol=SAFETY_PROTOCOL,
                mood_instruction=mood['instruction'],
                time_context=live_context,
                knowledge=knowledge,
                history=history,
                question=text
            )
            response = await self.llm.ainvoke(final_prompt)
            return response.content.strip()
        except Exception as e:
            logger.error(f"❌ Deep Thought Error: {e}")
            return f"[Emotion: Neutral] Á... Yui thấy hơi chóng mặt, đợi tớ một tí nhé."
    
    async def prepare_morning_greeting(self):
        live_info = self.senses.get_live_context()
        return await self.episodic_memory.get_daily_greeting(live_info)

    def _clean_response (self, text):
        clean = re.sub(r'[\(\[\*_].*?[\)\]\*_]', '', text)
        return clean.strip()

    async def save_memory(self):
        """Kích hoạt việc ghi nhật ký (Database)"""
        print(" [System] Brain đang ra lệnh lưu nhật ký vào DB...")
        await self.episodic_memory.write_daily_journal()

    async def write_daily_journal(self):
        """ Ủy quyền hoàn toàn cho MemoryHandler xử lý với SQLite"""
        try:
            await self.episodic_memory.write_daily_journal()
            logger.info("Yui đã cập nhật nhật ký vào Database thành công.")
        except Exception as e:
            logger.error(f"❌ Lỗi ghi nhật ký DB: {e}")

    async def rerank_knowledge(self, query, documents, top_k=3):
        if not documents: return []
        doc_list_str = "\n".join([f"doc_id_{i}: {doc}" for i, doc in enumerate(documents)])
        prompt = RERANK_PROMPT_TEMPLATE.format(query=query, doc_list_str=doc_list_str)
        try:
            response = await self.llm.ainvoke(prompt)
            content = response.content.strip()
            content = re.sub(r'```json|```', '', content).strip()
            json_match = re.search(r'\[.*\]', content, re.DOTALL)
            if json_match:
                scores = json.loads(json_match.group(0))
                if not isinstance(scores, list): return documents[:top_k]
                ranked_docs = []
                for item in scores:
                    try:
                        idx = int(item.get("id", item.get("doc_id", -1)))
                        score = float(item.get("score", 0))
                        if 0 <= idx < len(documents):
                            ranked_docs.append((score, documents[idx]))
                    except (ValueError, TypeError):
                        continue
                ranked_docs.sort(key=lambda x: x[0], reverse=True)
                return [doc for score, doc in ranked_docs[:top_k]]
            return documents[:top_k]
        except Exception as e:
           logger.error(f"Lỗi Rerank: {e}")
           return documents[:top_k]
    
    async def _get_refined_knowledge(self, query):
        try:
            raw_docs = self.cortex.recall(query)
            if isinstance(raw_docs, str):
                raw_docs_list = [] if raw_docs == "Không có ký ức liên quan" else [raw_docs]
            else: 
                raw_docs_list = raw_docs
            refined_list = await self.rerank_knowledge(query, raw_docs_list)
            return "\n".join(refined_list) if refined_list else "Không có ký ức liên quan."
        except Exception as e:
            logger.error(f"Rerank failed: {e}")
            return "Lỗi truy vấn ký ức"
        
    async def _logic_self_correction_action(self, text, knowledge):
        try:
            return await self._deep_thought_action(
                text = text,
                mood=self.mood_manager.get_level_info(),
                history=await self.episodic_memory.get_recent_chat(limit_lines=5),
                knowledge=knowledge,
                live_context=self.senses.get_live_context()
            )
        except Exception as e:
            logger.error(f"Logic Action Error: {e}")
            return "[Emotion: Neutral] Yui đang hơi rối trí, đợi tớ suy nghĩ lại nhé."
        
    # -- CÁC HÀM XỬ LÝ LOGIC CON (HELPER METHODS) --

    async def _handle_social_mode(self, text, mood_info, history):
        """ Xử lý luồng giao tiếp xã hội (System 1)"""
        logger.info("📡 [System 1] Chạy Local Ollama cho SOCIAL.")
        return await self._reflex_action(text, mood_info, history)
    
    async def _handle_logic_mode(self, text, mood_info, history, live_context):
        """ Xử lý luồng logic (System 2)"""
        logger.info("🚀 [System 2] Chạy Gemini cho LOGIC.")

        knowledge = await self._get_refined_knowledge(text)
        return await self._logic_self_correction_action(text, knowledge)
    
    async def _handle_deep_mode(self, text, mood_info, history, live_context):
        """Xử lý luồng suy tư sâu sắc (Default)"""
        knowledge = await self._get_refined_knowledge(text)
        return await self._deep_thought_action(
            text, mood_info, history, knowledge, live_context
        )
    
    def _finalize_response(self, user_in, raw_reply, path, mood_info):
        """Xử lý Regex, Mood và đóng gói kết quả cuối cùng"""
        # 1. Tách cảm xúc từ text
        emotion_match = re.search(r'\[Emotion: (\w+)\]', raw_reply)
        tag_name = emotion_match.group(1) if emotion_match else mood_info.get('mood_tag', 'Neutral')
        
        # 2. Lấy metadata ảnh
        emo_metadata = EMOTION_SET.get(tag_name, EMOTION_SET["Neutral"])
        image_path = emo_metadata.get("image_file")

        # 3. Làm sạch text hiển thị
        clean_reply = re.sub(r'[\(\[\*_].*?[\)\]\*_]', '', raw_reply)
        clean_reply = re.sub(r'^\[Emotion: \w+\]', '', clean_reply).strip()
        
        # 4. Lưu ký ức ngắn hạn (Buffer)
        if emo_metadata.get("save_memory", True):
            self.episodic_memory.add_to_buffer(user_in, f"[Emotion: {tag_name}] {clean_reply}")

        # 5. Cập nhật chỉ số Mood
        self._handle_mood_mechanic(user_in, raw_reply, tag_name)

        # 6. Trả về Dictionary chuẩn
        return {
            "content": f"[Emotion: {tag_name}] {clean_reply}",
            "path": path, 
            "image": image_path,
            "intensity": emo_metadata.get("intensity"),
            "elements": [image_path] if image_path else []
        } 
    async def think_and_reply(self, user_question):
        print(f"\n🧠 [THINKING] Input: {user_question}")

        # Bước 0: Bảo trì não bộ (Đã refactor ở bước trước)
        self.check_memory_decay()

        # Bước 1: Chuẩn bị dữ liệu (Routing & Context)
        path = await self.router.classify(user_question)
        
        history = await self.episodic_memory.get_recent_chat(limit_lines=10)
        mood_info = self.mood_manager.get_level_info()
        live_ctx = self.senses.get_live_context()

        # Bước 2: Điều phối xử lý (Execution)
        try:
            if path == "SOCIAL":
                reply_text = await self._handle_social_mode(user_question, mood_info, history)
            elif path == "LOGIC":
                reply_text = await self._handle_logic_mode(user_question, mood_info, history, live_ctx)
            else:
                reply_text = await self._handle_deep_mode(user_question, mood_info, history, live_ctx)
                
        except Exception as e:
            logger.error(f"Processing Error: {e}")
            reply_text = "[Emotion: Sad] Á, đầu tớ đau quá... (Lỗi xử lý)"

        # Bước 3: Đóng gói và trả về (Finalization)
        return self._finalize_response(user_question, reply_text, path, mood_info)
    
    def _handle_mood_mechanic(self, user_in, bot_out, tag_name):
        if "[FLAG: VIOLATION]" in bot_out:
            self.mood_manager.punish_violation()
            return
        delta = calculate_mood_delta(user_in, tag_name)
        if delta != 0:
            self.mood_manager.update_mood(delta)