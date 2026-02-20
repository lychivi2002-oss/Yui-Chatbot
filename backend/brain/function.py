import datetime
import os
import sqlite3
import logging
from contextlib import contextmanager
from .emotion import MOOD_LEVELS, get_dynamic_prompt

# Cấu hình logging
logger = logging.getLogger(__name__)

class BaseDatabaseHandler:
    def __init__(self, db_path):
        self.db_path = db_path
        os.makedirs(os.path.dirname(db_path), exist_ok = True)

    @contextmanager
    def connection(self):
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row

        try:
            yield conn
            conn.commit()
        except Exception as e:
            conn.rollback()
            raise e
        finally:
            conn.close()

# --- CLASS 1: MEMORY HANDLER (SQLite Version) ---
class MemoryHandler(BaseDatabaseHandler):
    def __init__(self, llm_model, db_path="data/yui_memory.db", file_path=None, max_turns=20):
        super().__init__(db_path)
        self.llm = llm_model
        self.max_turn = max_turns
        self.daily_buffer = []
        self._init_db()

    def _init_db(self):
        """Tạo bảng chat logs và journal"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                    CREATE TABLE IF NOT EXISTS chat_logs (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                        role TEXT,
                        content TEXT
                    )
                ''')
            cursor.execute('''
                    CREATE TABLE IF NOT EXISTS daily_journals (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        date TEXT UNIQUE,
                        content TEXT
                    )
                ''')                
        logger.info(f"✅ [Memory] Đã kết nối DB tại {self.db_path}")

    def add_to_buffer(self, user_msg, bot_msg):
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute("INSERT INTO chat_logs (role, content) VALUES (?, ?)", ("user", user_msg))
                cursor.execute("INSERT INTO chat_logs (role, content) VALUES (?, ?)", ("assistant", bot_msg))
                conn.commit()
        
    async def get_recent_chat(self, limit_lines=10):
        try:
            with self.connection() as conn:
                conn.row_factory = sqlite3.Row
                cursor = conn.cursor()
                cursor.execute("SELECT role, content FROM chat_logs ORDER BY id DESC LIMIT ?", (limit_lines * 2,))
                rows = cursor.fetchall()

            return "\n".join([f"{'User' if r['role'] == 'user' else 'Yui'}: {r['content']}" for r in reversed(rows)])
        except Exception as e:
            logger.error(f"Lỗi đọc history: {e}")
            return ""

    async def write_daily_journal(self, lookback_hours: int = 24):
        logger.info("✍️ [Journal] Yui đang viết nhật ký...")
        since= f"-{int(lookback_hours)} hourse"

        with self.connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT role, content FROM chat_logs WHERE timestamp >= datetime('now', ?) ORDER BY id ASC", (since,))
            logs = cursor.fetchall()

        if not logs: return
        log_text = "\n".join(f"{r['role']}: {r['content']}" for r in logs)[:4000]
        prompt = f"Dựa trên hội thoại:\n{log_text}\nHãy viết nhật ký kiểu Tsundere, tóm tắt sự kiện hôm nay."

        response = await self.llm.ainvoke(prompt)
        if content := response.content.strip():
            with self.connection() as conn:
                cursor = conn.cursor()
                cursor.execute("INSERT INTO daily_journals (date, content) VALUES (?, ?) ON CONFLICT(date) DO UPDATE SET content=excluded.content",
                             (datetime.datetime.now().strftime("%Y-%m-%d"), content))
    
    async def get_daily_greeting(self, live_context: str) -> str:
        """
        Tạo lời chào dựa trên nhật ký hôm qua và bối cảnh hiện tại.
        """
        # 1. Lấy nhật ký mới nhất từ SQLite
        with self.connection() as conn:
            row = conn.execute(
                "SELECT content FROM daily_journals ORDER BY id DESC LIMIT 1"
            ).fetchone()

        # 2. Xử lý trường hợp chưa có nhật ký (Ngày đầu tiên hoặc lỗi)
        if not row:
            return "Oa... Chào buổi sáng. Ông dậy rồi à? Tôi không có gì để nói đâu!"

        # 3. Gọi LLM tạo lời chào "có tâm"
        last_journal = row['content']
        prompt = (
            f"Nhật ký hôm qua của Yui: {last_journal}\n"
            f"Bối cảnh hiện tại: {live_context}\n"
            "Dựa vào đó, hãy viết một lời chào buổi sáng ngắn gọn, "
            "thể hiện tính cách Tsundere (vừa quan tâm vừa tỏ vẻ không quan tâm)."
        )
        if response := (await self.llm.ainvoke(prompt)).content.strip():
            return response
            
        return "Chào... (Yui vẫn còn đang ngái ngủ lắm)"
                            
# --- CLASS 2: MOOD MANAGER ---
class MoodManager(BaseDatabaseHandler):
    def __init__(self, db_path="data/yui_memory.db"):
        super().__init__(db_path)
        self._init_mood_table()
        self.refresh_state()

    def _init_mood_table(self):
        """Tạo bảng mood_state nếu chưa tồn tại"""
        try:
            with self.connection() as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS mood_state (
                        id INTEGER PRIMARY KEY,
                        affinity INTEGER DEFAULT 30,
                        mood_temp INTEGER DEFAULT 50,
                        energy INTEGER DEFAULT 100,
                        stress INTEGER DEFAULT 0,
                        updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
                    )
                ''')
                cursor.execute("""
                    INSERT OR IGNORE INTO mood_state (id, affinity, mood_temp, energy, stress) 
                    VALUES (1, 30, 50, 100, 0)
                """)
            logger.info(f"✅ [Mood] Đã khởi tạo bảng mood_state tại {self.db_path}")
        except Exception as e:
            logger.error(f"❌ [Mood] Lỗi khởi tạo bảng: {e}")

    def refresh_state(self):
        """Nạp dữ liệu từ DB vào các biến thành viên"""
        default_state = {"affinity": 30, "mood_temp": 50, "energy": 100, "stress": 0}
        try:
            with self.connection() as conn:
                cursor = conn.cursor()
                cursor.execute(
                    "SELECT affinity, mood_temp, energy, stress FROM mood_state WHERE id=1"
                )
                row = cursor.fetchone()
                if row:
                    self.affinity = int(row['affinity'])
                    self.mood_temp = int(row['mood_temp'])
                    self.energy = int(row['energy'])
                    self.stress = int(row['stress'])
                else:
                    self.affinity = default_state['affinity']
                    self.mood_temp = default_state['mood_temp']
                    self.energy = default_state['energy']
                    self.stress = default_state['stress']
        except Exception as e:
            logger.error(f"❌ [Mood] Lỗi refresh state: {e}")
            self.affinity = default_state['affinity']
            self.mood_temp = default_state['mood_temp']
            self.energy = default_state['energy']
            self.stress = default_state['stress']
        
        self.mood_score = self.affinity

    def _clamp(self, value):
        """Kẹp giá trị trong khoảng [0, 100]"""
        return max(0, min(100, value))

    def update_mood(self, delta):
        """
        Cập nhật tâm trạng dựa trên delta.
        Tính toán và lưu trực tiếp vào DB trong một transaction.
        """
        try:
            with self.connection() as conn:
                cursor = conn.cursor()
                
                cursor.execute(
                    "SELECT affinity, mood_temp, energy, stress FROM mood_state WHERE id=1"
                )
                row = cursor.fetchone()
                
                if not row:
                    logger.warning("⚠️ [Mood] Không tìm thấy mood_state, khởi tạo mặc định")
                    return self.affinity
                
                affinity = float(row['affinity'])
                mood_temp = float(row['mood_temp'])
                energy = float(row['energy'])
                stress = float(row['stress'])
                
                mood_temp += delta * 3
                
                if delta > 0:
                    affinity += delta * 0.5
                    stress -= delta * 0.8
                else:
                    affinity += delta * 1.2
                    stress += abs(delta) * 2.0
                
                affinity = self._clamp(affinity)
                mood_temp = self._clamp(mood_temp)
                stress = self._clamp(stress)
                energy = self._clamp(energy)
                
                cursor.execute("""
                    UPDATE mood_state
                    SET affinity = ?,
                        mood_temp = ?,
                        energy = ?,
                        stress = ?,
                        updated_at = CURRENT_TIMESTAMP
                    WHERE id = 1
                """, (int(affinity), int(mood_temp), int(energy), int(stress)))
                
                self.affinity = affinity
                self.mood_temp = mood_temp
                self.energy = energy
                self.stress = stress
                self.mood_score = affinity
                
            logger.info(f"✨ Mood Updated | Affinity: {self.affinity:.1f} | Stress: {self.stress:.1f}")
            return self.affinity
        except Exception as e:
            logger.error(f"❌ [Mood] Lỗi update mood: {e}")
            return self.affinity

    def punish_violation(self):
        """Áp dụng hình phạt vi phạm"""
        logger.warning("🚫 Kích hoạt hình phạt vi phạm!")
        try:
            with self.connection() as conn:
                cursor = conn.cursor()
                
                cursor.execute(
                    "SELECT affinity, mood_temp, energy, stress FROM mood_state WHERE id=1"
                )
                row = cursor.fetchone()
                
                if row:
                    affinity = self._clamp(float(row['affinity']) - 15)
                    mood_temp = self._clamp(float(row['mood_temp']) - 30)
                    stress = self._clamp(float(row['stress']) + 40)
                    energy = self._clamp(float(row['energy']) - 20)
                    
                    cursor.execute("""
                        UPDATE mood_state
                        SET affinity = ?,
                            mood_temp = ?,
                            energy = ?,
                            stress = ?,
                            updated_at = CURRENT_TIMESTAMP
                        WHERE id = 1
                    """, (int(affinity), int(mood_temp), int(energy), int(stress)))
                    
                    self.affinity = affinity
                    self.mood_temp = mood_temp
                    self.energy = energy
                    self.stress = stress
                    self.mood_score = affinity
        except Exception as e:
            logger.error(f"❌ [Mood] Lỗi punish violation: {e}")

    def get_level_info(self):
        """Lấy thông tin level hiện tại dựa trên affinity"""
        score_to_check = int(self.affinity)
        current_level_name = "Stranger"
        level_data = MOOD_LEVELS["Stranger"]

        for name, data in MOOD_LEVELS.items():
            min_v = data.get("min", 0)
            max_v = data.get("max", 100)
            if min_v <= score_to_check <= max_v:
                current_level_name = name
                level_data = data
                break

        return {
            "level": current_level_name,
            "desc": level_data.get("desc", "Bình thường"),
            "instruction": get_dynamic_prompt(score_to_check),
            "mood_tag": level_data.get("allowed_tags", ["Neutral"])[0],
            "affinity": self.affinity,
            "energy": self.energy,
            "stress": self.stress
        }