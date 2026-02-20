import React from 'react';
import { X, Plus, MessageSquare, Trash2 } from 'lucide-react';

const ChatSidebar = ({ 
  isOpen, 
  onClose, 
  darkMode, 
  historyList, 
  currentSessionId, 
  onLoadSession, 
  onDeleteSession, 
  onNewChat 
}) => {
  return (
    <>
      {/* 1. LỚP PHỦ MỜ (Overlay) - Bấm ra ngoài là đóng */}
      {isOpen && (
        <div 
          className="fixed inset-0 z-40 bg-black/50 backdrop-blur-sm transition-opacity"
          onClick={onClose}
        />
      )}

      {/* 2. THANH SIDEBAR CHÍNH */}
      <div className={`fixed inset-y-0 left-0 w-72 z-50 transform transition-transform duration-300 ease-in-out border-r flex flex-col
        ${isOpen ? 'translate-x-0' : '-translate-x-full'} 
        ${darkMode ? 'bg-[#1a1a1a] border-white/10' : 'bg-gray-100 border-black/5 shadow-2xl'}`}>
        
        {/* Header */}
        <div className="p-4 flex items-center justify-between border-b border-white/5">
            <span className={`font-bold text-lg ${darkMode ? 'text-gray-200' : 'text-gray-800'}`}>History</span>
            <button onClick={onClose} className={`p-1 rounded ${darkMode ? 'hover:bg-white/10 text-gray-400' : 'hover:bg-black/5 text-gray-600'}`}>
                <X size={20}/>
            </button>
        </div>

        {/* Nút New Chat */}
        <div className="p-4">
            <button onClick={onNewChat} className={`w-full py-3 rounded-xl flex items-center justify-center gap-2 font-semibold transition-all shadow-md transform active:scale-95
                ${darkMode ? 'bg-orange-600 hover:bg-orange-500 text-white' : 'bg-black text-white hover:bg-gray-800'}`}>
                <Plus size={18} /> New Chat
            </button>
        </div>

        {/* Danh sách Lịch sử */}
        <div className="flex-1 overflow-y-auto px-2 space-y-1 pb-4">
            {historyList.length === 0 && (
                <div className="text-center text-xs opacity-50 mt-10 italic">Chưa có lịch sử chat nào.</div>
            )}
            
            {historyList.map((item) => (
                <div key={item.id} 
                    onClick={() => onLoadSession(item.id)}
                    className={`group p-3 rounded-lg cursor-pointer flex items-center justify-between transition-all duration-200
                    ${currentSessionId === item.id 
                        ? (darkMode ? 'bg-white/10 text-orange-400 border border-orange-500/30' : 'bg-white shadow text-black border border-gray-200') 
                        : (darkMode ? 'hover:bg-white/5 text-gray-400' : 'hover:bg-gray-200 text-gray-600')}`}
                >
                    <div className="flex items-center gap-3 overflow-hidden">
                        <MessageSquare size={16} className="shrink-0 opacity-70"/>
                        <span className="truncate text-sm font-medium">{item.title}</span>
                    </div>
                    
                    {/* Nút Xóa (Chỉ hiện khi hover) */}
                    <button 
                        onClick={(e) => { e.stopPropagation(); onDeleteSession(item.id); }} 
                        className="opacity-0 group-hover:opacity-100 p-1.5 rounded-md hover:bg-red-500/20 hover:text-red-500 transition-all"
                        title="Xóa cuộc trò chuyện này"
                    >
                        <Trash2 size={14} />
                    </button>
                </div>
            ))}
        </div>

        {/* Footer nhỏ */}
        <div className={`p-3 text-center border-t text-[10px] ${darkMode ? 'border-white/5 text-gray-600' : 'border-black/5 text-gray-400'}`}>
            Yui Cognitive System v2.0
        </div>
      </div>
    </>
  );
};

export default ChatSidebar;