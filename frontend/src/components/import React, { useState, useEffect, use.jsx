import React, { useState, useEffect, useRef } from 'react';
import { ArrowLeft, Send, Paperclip, Mic, X, Copy, Check, Menu } from 'lucide-react'; 
import ReactMarkdown from 'react-markdown';
import remarkGfm from 'remark-gfm';
import { Prism as SyntaxHighlighter } from 'react-syntax-highlighter';
import { vscDarkPlus, prism } from 'react-syntax-highlighter/dist/esm/styles/prism';
import ChatSidebar from './ChatSidebar';

// --- 1. COMPONENT RIÊNG ĐỂ XỬ LÝ KHỐI CODE ---
const CodeBlock = ({ language, children, darkMode }) => {
  const [isCopied, setIsCopied] = useState(false);

  const handleCopy = () => {
    navigator.clipboard.writeText(String(children)); 
    setIsCopied(true); 
    setTimeout(() => setIsCopied(false), 2000); 
  };

  return (
    <div className="rounded-lg overflow-hidden my-4 border border-white/10 shadow-lg font-sans">
      <div className="bg-black/40 px-3 py-1.5 text-xs text-gray-400 border-b border-white/5 flex justify-between items-center select-none">
        <span className="font-mono font-bold text-orange-400/80 uppercase">{language || 'code'}</span>
        <button 
          onClick={handleCopy} 
          className="flex items-center gap-1.5 hover:text-white transition-colors py-0.5 px-2 rounded hover:bg-white/5"
        >
          {isCopied ? <Check size={14} className="text-green-400"/> : <Copy size={14}/>}
          <span>{isCopied ? 'Đã copy' : 'Copy'}</span>
        </button>
      </div>
      <SyntaxHighlighter
        style={darkMode ? vscDarkPlus : prism}
        language={language}
        PreTag="div"
        customStyle={{ margin: 0, borderRadius: 0, fontSize: '14px' }}
      >
        {children}
      </SyntaxHighlighter>
    </div>
  );
};

// --- 2. COMPONENT CHÍNH ---
const ChatInterface = ({ onBack, characterId, darkMode = true }) => { 
  // State cho Sidebar
  const [isSidebarOpen, setIsSidebarOpen] = useState(false);
  const [currentSessionId, setCurrentSessionId] = useState(null);
  const [historyList, setHistoryList] = useState([
    { id: 1, title: "Giải thích AI cho người mới" },
    { id: 2, title: "Project React Next.js" }
  ]);

  // UI Themes
  const themes = {
    yui: {
      name: "Yui",
      version: "GPT-4o",
      avatar: "/Yui_avatar.png",
      bgBadge: "bg-orange-500/10 text-orange-600 dark:text-orange-400",
      glowColor: "from-orange-400/40 via-orange-100/10 to-transparent", 
      suggestions: [
        { text: "Giải thích Lượng tử", sub: "Phong cách cục súc" },
        { text: "Phân tích code", sub: "Tìm lỗi logic Python" },
      ]
    },
    moe: {
      name: "Moe",
      version: "Claude-3.5",
      avatar: "/Moe_avatar.png",
      bgBadge: "bg-pink-500/10 text-pink-600 dark:text-pink-400",
      glowColor: "from-pink-400/40 via-pink-100/10 to-transparent", 
      suggestions: [
        { text: "Hôm nay buồn quá", sub: "Tâm sự chữa lành" },
      ]
    }
  };

  const theme = themes[characterId] || themes['yui'];
  const bgColor = darkMode ? "bg-[#212121]" : "bg-[#ffffff]";
  const textColor = darkMode ? "text-gray-100" : "text-gray-800";
  const borderColor = darkMode ? "border-white/10" : "border-black/5";

  const [messages, setMessages] = useState([]);
  const [inputValue, setInputValue] = useState("");
  const [isTyping, setIsTyping] = useState(false);
  const [zoomedImage, setZoomedImage] = useState(null);
  
  const scrollRef = useRef(null);
  const inputRef = useRef(null); 

  // Logic Sidebar
  const handleNewChat = () => {
    setMessages([]);
    setCurrentSessionId(null);
    setIsSidebarOpen(false);
  };

  const handleLoadSession = (id) => {
    setCurrentSessionId(id);
    setIsSidebarOpen(false);
  };

  const handleDeleteSession = (id) => {
    setHistoryList(prev => prev.filter(item => item.id !== id));
  };

  // Logic Input & Scroll
  useEffect(() => {
    if (inputRef.current) {
      inputRef.current.style.height = 'auto'; 
      inputRef.current.style.height = `${inputRef.current.scrollHeight}px`; 
    }
  }, [inputValue]);

  useEffect(() => {
    if (scrollRef.current) scrollRef.current.scrollIntoView({ behavior: "smooth" });
  }, [messages]);

  const handleSend = async (text = null) => {
    const msgText = text || inputValue;
    if (!msgText.trim()) return;

    setMessages(prev => [...prev, { id: Date.now(), sender: 'user', text: msgText }]);
    setInputValue("");
    if (inputRef.current) inputRef.current.style.height = 'auto';
    setIsTyping(true);

    try {
      const response = await fetch('http://127.0.0.1:8000/chat', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ message: msgText, character_id: characterId })
      });
      const data = await response.json();
      setMessages(prev => [...prev, { id: Date.now() + 1, sender: 'ai', text: data.content }]);
    } catch (error) {
      setMessages(prev => [...prev, { id: Date.now(), sender: 'ai', text: "Lỗi kết nối server." }]);
    } finally {
      setIsTyping(false);
    }
  };

  const handleKeyDown = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSend();
    }
  };

  return (
    <div className={`fixed inset-0 z-[9999] flex flex-col font-sans ${bgColor} ${textColor} transition-colors duration-500 overflow-hidden`}>
      
      {/* SIDEBAR */}
      <ChatSidebar 
        isOpen={isSidebarOpen}
        onClose={() => setIsSidebarOpen(false)}
        darkMode={darkMode}
        historyList={historyList}
        currentSessionId={currentSessionId}
        onLoadSession={handleLoadSession}
        onDeleteSession={handleDeleteSession}
        onNewChat={handleNewChat}
      />

      {/* BACKGROUND GLOW */}
      <div className="absolute inset-0 overflow-hidden pointer-events-none">
         <div className={`absolute top-1/2 left-1/2 -translate-x-1/2 -translate-y-1/2 w-[800px] h-[800px] bg-gradient-to-r ${theme.glowColor} blur-[150px] opacity-60 rounded-full`} />
      </div>

      {/* HEADER */}
      <div className={`flex items-center justify-between px-4 py-3 shrink-0 relative z-10 ${darkMode ? 'border-b border-white/5' : 'border-b border-black/5'}`}>
        <div className="flex items-center gap-3">
          <button onClick={() => setIsSidebarOpen(true)} className={`p-2 rounded-lg transition-colors ${darkMode ? 'hover:bg-white/10' : 'hover:bg-black/5'}`}>
            <Menu size={20} className={darkMode ? 'text-gray-400' : 'text-gray-600'} />
          </button>
          <button onClick={onBack} className={`p-2 rounded-lg transition-colors ${darkMode ? 'hover:bg-white/10' : 'hover:bg-black/5'}`}>
            <ArrowLeft size={20} className={darkMode ? 'text-gray-400' : 'text-gray-600'} />
          </button>
          <div className="flex items-center gap-2">
            <span className="text-lg font-semibold">{theme.name}</span>
            <span className={`text-xs px-2 py-0.5 rounded font-medium ${theme.bgBadge}`}>{theme.version}</span>
          </div>
        </div>
      </div>

      {/* CHAT LIST */}
      <div className="flex-1 overflow-y-auto flex justify-center w-full relative z-10 scrollbar-hide">
        <div className="w-full max-w-4xl px-4 pb-32 pt-6">
          {messages.length === 0 ? (
            <div className="flex flex-col items-center justify-center min-h-[60vh]">
              <img src={theme.avatar} className="w-24 h-24 rounded-full mb-8 border-2 border-white/10" alt="avatar" />
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4 w-full max-w-2xl">
                {theme.suggestions.map((item, idx) => (
                  <button key={idx} onClick={() => handleSend(item.text)} className={`p-4 rounded-xl border text-left transition-all ${darkMode ? 'bg-[#2a2a2a] border-white/10 hover:bg-white/5' : 'bg-white border-black/5 hover:bg-gray-50'}`}>
                    <div className="font-semibold">{item.text}</div>
                    <div className="text-sm opacity-50">{item.sub}</div>
                  </button>
                ))}
              </div>
            </div>
          ) : (
            <div className="space-y-8">
              {messages.map((msg) => (
                <div key={msg.id} className={`flex gap-4 ${msg.sender === 'user' ? 'justify-end' : 'justify-start'}`}>
                  {msg.sender === 'ai' && <img src={theme.avatar} className="w-8 h-8 rounded-full" alt="ai" />}
                  <div className={`max-w-[85%] p-4 rounded-2xl ${msg.sender === 'user' ? (darkMode ? 'bg-[#2F2F2F]' : 'bg-gray-100') : ''}`}>
                    <ReactMarkdown 
                        remarkPlugins={[remarkGfm]}
                        components={{
                            code: (props) => <CodeBlock {...props} darkMode={darkMode} />
                        }}
                    >
                        {msg.text}
                    </ReactMarkdown>
                  </div>
                </div>
              ))}
              {isTyping && <div className="text-sm italic opacity-50">Yui đang trả lời...</div>}
              <div ref={scrollRef} />
            </div>
          )}
        </div>
      </div>

      {/* INPUT BOX */}
      <div className="absolute bottom-0 left-0 w-full p-4 flex justify-center z-20">
        <div className={`w-full max-w-3xl flex items-center p-2 rounded-3xl border ${darkMode ? 'bg-[#2F2F2F] border-white/10' : 'bg-white border-black/10 shadow-lg'}`}>
          <button className="p-3 opacity-50 hover:opacity-100"><Paperclip size={20}/></button>
          <textarea 
            ref={inputRef}
            value={inputValue}
            onChange={(e) => setInputValue(e.target.value)}
            onKeyDown={handleKeyDown}
            className="flex-1 bg-transparent border-none focus:ring-0 px-4 py-2 resize-none max-h-40"
            placeholder="Nhập tin nhắn..."
          />
          <button onClick={() => handleSend()} className="p-3 bg-orange-500 text-white rounded-full hover:bg-orange-600 transition-all">
            <Send size={18} />
          </button>
        </div>
      </div>
    </div>
  );
};

export default ChatInterface;