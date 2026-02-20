import ollama
import re
import logging

logger = logging.getLogger(__name__)

class YuiRouter:
    def __init__(self, local_llm):
        self.local_llm = local_llm

    def _fast_social_gate(self, text: str) -> bool:
        """TẦNG 0: Nới lỏng giới hạn để bắt được nhiều câu chào hỏi hơn"""
        q = text.lower().strip()
        # Nâng giới hạn từ 12 lên 30 ký tự để bắt được cả "Chào Yui, buổi sáng tốt lành"
        if len(q) <= 30 and re.search(r"\b(chào|hi|hello|ok|oke|ê|yui|helo|tạm biệt|bye)\b", q):
            return True
        return False

    def _heuristic_gate(self, text: str) -> str:
        """TẦNG 1: Ưu tiên nhận diện SOCIAL trước LOGIC"""
        q = text.lower()
        
        # Kiểm tra SOCIAL trước
        logic_indicators = ["thuyết", "tại sao", "giải thích", "nguyên lý", "công thức", "hướng dẫn", "tính toán",
    "kinh tế", "chính trị", "địa lý", "lịch sử", "gdp", "lạm phát", "thị trường", "việt nam"]
        if any(k in q for k in logic_indicators):
            return "LOGIC"

    # 2. Kiểm tra SOCIAL sau
        social_keywords = ["khỏe không", "buồn", "vui", "đi chơi", "thấy thế nào", "cảm ơn", "xin lỗi", "yêu", "ghét"]
        if any(k in q for k in social_keywords):
            return "SOCIAL"
        
        return None

    async def classify(self, text: str) -> str:
        """Hệ thống định tuyến với Prompt mới (Few-shot)"""
        
        if self._fast_social_gate(text):
            logger.info("⚡ [Router] Tầng 0: FAST-TRACK SOCIAL")
            return "SOCIAL"

        heuristic_decision = self._heuristic_gate(text)
        if heuristic_decision:
            logger.info(f"📡 [Router] Tầng 1: HEURISTIC {heuristic_decision}")
            return heuristic_decision

        # 3. TẦNG 2: Sử dụng Few-shot Prompting để "dạy" Llama 1B phân loại
        prompt = (
            "Classify input as SOCIAL or LOGIC.\n"
            "SOCIAL: Greetings, feelings, teasing, or personal talk.\n"
            "LOGIC: Science, facts, complex explanations, or 'how-to'.\n\n"
            "Examples:\n"
            "- 'Chào buổi sáng': SOCIAL\n"
            "- 'Cậu nghĩ sao về tớ?': SOCIAL\n"
            "- 'Thế giới có bao nhiêu nước?': LOGIC\n"
            "- 'Giải thích thuật toán RAG': LOGIC\n\n"
            f"Input: {text}\n"
            "Decision (ONLY one word):"
        )

        try:
            response = await self.local_llm.ainvoke(prompt)
            content = response.content.upper()

            # Đổi Fail-safe mặc định sang SOCIAL để Yui thân thiện hơn
            if "SOCIAL" in content and "LOGIC" not in content:
                decision = "SOCIAL"
            else:
                decision = "LOGIC"

            logger.info(f"🧠 [Router] Tầng 2: LLM FEW-SHOT → {decision}")
            return decision

        except Exception as e:
            logger.error(f"⚠️ Router Error: {e}")
            return "LOGIC" # Khi lỗi, ưu tiên phản xạ xã giao