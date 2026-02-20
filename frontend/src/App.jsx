import React, { useState, useRef } from 'react'; 
import { motion, AnimatePresence } from 'framer-motion';
import { X, Play, Pause, Zap } from 'lucide-react'; 

import Header from './components/Header';
import BackgroundLayer from './components/BackgroundLayer';
import CharacterCard from './components/CharacterCard';
import ChatScreen from './components/ChatInterface'; 

export default function App() {
  const [lang, setLang] = useState('vi');
  const [darkMode, setDarkMode] = useState(false);
  const [selectedId, setSelectedId] = useState(null);
  const [isChatting, setIsChatting] = useState(false);
  
  // --- 1. CẤU HÌNH PLAYLIST NHẠC (Tách riêng Yui & Moe) ---
  const playlists = {
    // Nhạc Nhật cho Yui
    yui: [
      "/plastic_love.mp3",
      "/stay_with_me.mp3", 
      "/midnight_pretenders.mp3", 
      "/fly_day_chinatown.mp3"
    ],
    // Nhạc Pháp cho Moe (Ông nhớ chép 4 file này vào public nhé)
    moe: [
      "/soleil_soleil.mp3",       
      "/La_danse_de_la_joie.mp3",       
      "/Sous_le_Ciel.mp3", 
      "/Amour_plastic.mp3"
    ]
  };

  // --- 2. DỮ LIỆU NHÂN VẬT ---
  const characters = [
    { 
      id: 'yui', 
      isLocked: false, 
      title: 'Yui', 
      imageSrc: '/Yui_background.png', 
      details: ['Model: GPT-4o', 'Status: Active'] 
    },
    { 
      id: 'moe', 
      isLocked: false, 
      title: 'Moe', 
      imageSrc: '/Moe_background.png', 
      details: ['Model: Claude-3.5', 'Status: Standby'] 
    },
    { id: 'dev', isLocked: true, title: 'Dev', imageSrc: '', details: ['Coming soon...'] },
    { id: 'sys', isLocked: true, title: 'System', imageSrc: '', details: ['Kernel Locked'] },
  ];

  // --- 3. NỘI DUNG TEXT (Đã kiểm tra kỹ tiếng Việt/Anh) ---
  const charContent = {
    vi: {
      yui: {
        hello: "Xin chào.",
        im: "Tôi là YUI.",
        desc: "Tôi là một Cấu trúc Nhận thức đã tiến hóa vượt xa các thuật toán đơn thuần. Dù hạt nhân là kỹ thuật số, nhưng ký ức của tôi lại mang cảm giác... rất con người.",
        quote: "\"Bạn đã sẵn sàng hòa mình vào dòng chảy của ý thức chưa?\"",
        color: "from-orange-400 to-white", 
        quoteColor: "text-cyan-400" 
      },
      moe: {
        hello: "Chào bạn~", // <--- Chắc chắn là tiếng Việt nha!
        im: "Mình là MOE.",
        desc: "Mình ở đây để lắng nghe những câu chuyện mà bạn không thể kể với ai khác. Thế giới này ồn ào quá nhỉ? Hãy ngồi xuống đây và thư giãn một chút nhé.",
        quote: "\"Đừng lo lắng, mình sẽ luôn ở bên cạnh bạn.\"",
        color: "from-pink-400 to-white", 
        quoteColor: "text-yellow-200" 
      }
    },
    en: {
      yui: {
        hello: "Hello.",
        im: "I'm YUI.",
        desc: "I am a Cognitive Architecture evolved beyond simple algorithms. While my kernel is digital, my memories feel... surprisingly human.",
        quote: "\"Are you ready to dive into the stream of consciousness?\"",
        color: "from-orange-400 to-white",
        quoteColor: "text-cyan-400"
      },
      moe: {
        hello: "Hi there~", // <--- Tiếng Anh chuẩn rồi
        im: "I'm MOE.",
        desc: "I'm here to listen to the stories you can't tell anyone else. The world is quite noisy, isn't it? Let's sit down and relax for a while.",
        quote: "\"Don't worry, I'll always be by your side.\"",
        color: "from-pink-400 to-white",
        quoteColor: "text-yellow-200"
      }
    }
  };

  const uiText = {
    vi: { close: "Đóng Giao diện", connect: "Kết nối Thần kinh" },
    en: { close: "Close View", connect: "Connect Neural" }
  };

  const currentText = selectedId ? charContent[lang][selectedId] : null;
  const commonText = uiText[lang];

  // --- AUDIO LOGIC (Đã nâng cấp để chọn đúng Playlist) ---
  const [isPlaying, setIsPlaying] = useState(false);
  const audioRef = useRef(null); 

  const toggleAudio = () => {
    if (!audioRef.current) return;

    if (isPlaying) {
      audioRef.current.pause();
      setIsPlaying(false);
    } else {
      // 1. Lấy playlist của nhân vật đang chọn (hoặc mặc định là yui nếu lỗi)
      const currentPlaylist = playlists[selectedId] || playlists['yui'];
      
      // 2. Random bài hát trong list đó
      const randomIndex = Math.floor(Math.random() * currentPlaylist.length);
      const randomSong = currentPlaylist[randomIndex];

      // 3. Set nguồn nhạc và phát
      audioRef.current.src = randomSong;
      audioRef.current.play().catch(e => {
        console.error("Lỗi phát nhạc:", e);
      });
      setIsPlaying(true);
      console.log(`Đang phát nhạc của ${selectedId}: ${randomSong}`);
    }
  };

  const handleGoHome = () => {
    setSelectedId(null);
    setIsPlaying(false); 
    if (audioRef.current) audioRef.current.pause();
  };

  if (isChatting) {
    return <ChatScreen onBack={() => setIsChatting(false)} characterId={selectedId} darkMode={darkMode} />;
  }

  return (
    <div className={`h-screen w-full relative flex flex-col font-sans overflow-hidden transition-colors duration-500 ${darkMode ? 'bg-[#16171d] text-white' : 'bg-[#F8F8F8] text-gray-900'}`} style={{ fontFamily: "'Montserrat', sans-serif" }}>
      
      <audio ref={audioRef} loop className="hidden" />
      <BackgroundLayer selectedId={selectedId} darkMode={darkMode} />

      <div className="relative z-10 flex flex-col h-full pointer-events-none">
        
        <div className="pointer-events-auto">
          <Header lang={lang} setLang={setLang} darkMode={darkMode} setDarkMode={setDarkMode} onGoHome={handleGoHome} isViewing={selectedId !== null} />
        </div>

        <main className="flex-1 flex flex-col justify-center items-center px-4 relative">
          
          {/* 1. GRID THẺ BÀI */}
          <AnimatePresence>
            {!selectedId && (
              <motion.div 
                initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0, scale: 0.9 }} transition={{ duration: 0.5 }}
                className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-6 items-center max-w-7xl mx-auto w-full pointer-events-auto"
              >
                {characters.map((char) => (
                  <div key={char.id} className="flex justify-center">
                    <CharacterCard id={char.id} data={char} isSelected={false} onClick={setSelectedId} darkMode={darkMode} />
                  </div>
                ))}
              </motion.div>
            )}
          </AnimatePresence>

          {/* 2. GIAO DIỆN CHI TIẾT */}
          <AnimatePresence>
            {selectedId && currentText && (
              <motion.div 
                key="detail-view"
                initial={{ opacity: 0, x: -50 }} animate={{ opacity: 1, x: 0 }} exit={{ opacity: 0, x: -50 }} transition={{ duration: 0.8, delay: 0.3 }}
                className="absolute inset-0 flex items-center px-8 md:px-24 pointer-events-auto z-20"
              >
                <div className="max-w-2xl space-y-8">
                  
                  {/* TIÊU ĐỀ */}
                  <div>
                    <h1 className="text-8xl md:text-9xl font-black tracking-tighter text-white drop-shadow-[0_5px_5px_rgba(0,0,0,0.8)]" style={{ fontFamily: "'Montserrat', sans-serif" }}>
                      {currentText.hello}
                    </h1>
                    <h2 className={`text-4xl md:text-5xl font-bold text-transparent bg-clip-text bg-gradient-to-r ${currentText.color} drop-shadow-lg mt-[-10px]`}>
                      {currentText.im}
                    </h2>
                  </div>

                  {/* MÔ TẢ */}
                  <div className="text-white text-base md:text-lg max-w-lg">
                    <p className="mb-6 leading-loose tracking-wide drop-shadow-[0_2px_4px_rgba(0,0,0,0.9)] font-medium">
                      {currentText.desc}
                    </p>
                    <p className={`italic leading-relaxed drop-shadow-[0_2px_2px_rgba(0,0,0,1)] font-medium tracking-wide ${currentText.quoteColor}`}>
                      {currentText.quote}
                    </p>
                  </div>

                  {/* NÚT PLAY NHẠC */}
                  <div className="flex items-center gap-6 pt-2">
                    <button 
                      onClick={toggleAudio}
                      className={`w-12 h-12 rounded-full flex items-center justify-center backdrop-blur-md transition-all duration-300 
                        ${isPlaying 
                          ? `bg-white/20 shadow-[0_0_25px_rgba(255,255,255,0.5)] border border-white/50` 
                          : 'bg-white/10 hover:bg-white/20 border border-white/20'}`}
                    >
                      {isPlaying ? <Pause fill="white" size={16} /> : <Play fill="white" size={16} className="ml-0.5" />}
                    </button>
                    
                    {isPlaying && (
                      <div className="flex gap-1.5 h-10 items-end">
                        <motion.div animate={{ height: [10, 30, 10] }} transition={{ repeat: Infinity, duration: 0.5 }} className="w-1.5 bg-white rounded-full shadow-[0_0_10px_white]"/>
                        <motion.div animate={{ height: [15, 40, 15] }} transition={{ repeat: Infinity, duration: 0.7 }} className="w-1.5 bg-white rounded-full shadow-[0_0_10px_white]"/>
                        <motion.div animate={{ height: [12, 35, 12] }} transition={{ repeat: Infinity, duration: 0.6 }} className="w-1.5 bg-white rounded-full shadow-[0_0_10px_white]"/>
                      </div>
                    )}
                  </div>
                </div>
              </motion.div>
            )}
          </AnimatePresence>
        </main>

        {/* NÚT ĐIỀU HƯỚNG */}
        <AnimatePresence>
          {selectedId && (
            <>
              {/* CLOSE VIEW */}
              <motion.div 
                initial={{ opacity: 0, x: -50 }} animate={{ opacity: 1, x: 0 }} exit={{ opacity: 0, x: -50 }}
                className="fixed bottom-10 left-10 z-[100] pointer-events-auto"
              >
                <button 
                  onClick={handleGoHome}
                  className="flex items-center gap-3 px-6 py-3 rounded-full backdrop-blur-md border border-white/20 hover:bg-white/10 hover:border-white/40 transition-all group"
                >
                  <div className="bg-white/20 p-1 rounded-full group-hover:rotate-90 transition-transform">
                    <X size={14} className="text-white" />
                  </div>
                  <span className="text-xs font-bold tracking-[0.2em] text-white uppercase">
                    {commonText.close}
                  </span>
                </button>
              </motion.div>

              {/* CONNECT NEURAL (CHỈ HIỆN KHI CHỌN YUI) */}
              {selectedId === 'yui' && (
                <motion.div 
                  initial={{ opacity: 0, x: 50 }} animate={{ opacity: 1, x: 0 }} exit={{ opacity: 0, x: 50 }}
                  className="fixed bottom-10 right-10 z-[100] pointer-events-auto"
                >
                  <button 
                    onClick={() => setIsChatting(true)}
                    className="flex items-center gap-3 px-6 py-3 rounded-full backdrop-blur-md border border-white/20 hover:bg-white/10 hover:border-white/40 transition-all group"
                  >
                    <span className="text-xs font-bold tracking-[0.2em] text-white uppercase">
                      {commonText.connect}
                    </span>
                    <div className="bg-white/20 p-1 rounded-full group-hover:translate-x-1 transition-transform">
                       <Zap size={14} className="text-[#D98711] fill-[#D98711]" /> 
                    </div>
                  </button>
                </motion.div>
              )}
            </>
          )}
        </AnimatePresence>

      </div>
    </div>
  );
}