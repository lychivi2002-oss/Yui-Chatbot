import React from 'react';
import { motion, AnimatePresence } from 'framer-motion';

const BackgroundLayer = ({ selectedId, darkMode }) => {
  // Logic chọn ảnh nền
  let activeSplash = "";
  
  if (selectedId === 'yui') {
    // YUI: Tokyo Cyberpunk
    activeSplash = darkMode ? "/splash_dark.png" : "/spalsh_light 1.png"; 
  } else if (selectedId === 'moe') {
    // MOE: Paris Romance 
    activeSplash = darkMode ? "/Moe_dark.png" : "/Moe_light.png"; 
  }

  return (
    <div className="fixed inset-0 z-0 pointer-events-none overflow-hidden transition-colors duration-700">
      <AnimatePresence mode="wait">
        {selectedId ? (
          <motion.div 
            key={selectedId + (darkMode ? '-dark' : '-light')} 
            className="absolute inset-0"
            initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }} transition={{ duration: 1 }}
          >
            {/* 1. ẢNH NỀN */}
            <motion.img 
              key={activeSplash}
              src={activeSplash} 
              alt="Background" 
              initial={{ scale: 1.1 }} animate={{ scale: 1 }}
              transition={{ duration: 1.5, ease: "easeOut" }}
              className="w-full h-full object-cover" 
            />
            
            {/* 2. LỚP PHỦ (Gradient) - QUAY VỀ MÀU ĐEN CỔ ĐIỂN */}
            {selectedId === 'yui' ? (
              // --- YUI LAYERS ---
              <>
                {/* Gradient đen từ trên xuống để làm nền cho Header */}
                <div className="absolute top-0 left-0 right-0 h-40 bg-gradient-to-b from-black/80 via-black/40 to-transparent z-10" />
                
                {/* Gradient đen từ trái sang để làm nền cho Chữ */}
                <div className="absolute inset-y-0 left-0 w-full md:w-[70%] bg-gradient-to-r from-black/70 via-black/30 to-transparent z-0" />
              </>
            ) : (
              // --- MOE LAYERS ---
              <>
                <div className="absolute top-0 left-0 right-0 h-40 bg-gradient-to-b from-black/60 via-black/30 to-transparent z-10" />
                
                <div className="absolute inset-y-0 left-0 w-full md:w-[60%] bg-gradient-to-r from-black/60 via-black/20 to-transparent z-0" />
                
                {/* Lớp phủ màu hồng nhẹ (chỉ hiện khi tối) */}
                <div className={`absolute inset-0 pointer-events-none
                  ${darkMode ? 'bg-pink-500/10 mix-blend-overlay' : 'bg-transparent'}`} 
                />
              </>
            )}
            
            {/* Lớp phủ chung đồng bộ */}
            <div className={`absolute inset-0 ${darkMode ? 'bg-black/20' : 'bg-black/5'}`} />
          </motion.div>
        ) : (
          /* MÀN HÌNH CHỜ (LOBBY) */
          <motion.div
            key="default-bg"
            initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }}
            className={`absolute inset-0 flex items-center justify-center ${darkMode ? 'bg-[#16171d]' : 'bg-[#F8F8F8]'}`}
          >
             <div className="absolute w-[600px] h-[600px] bg-[#D98711] rounded-full blur-[120px] opacity-20 animate-pulse" />
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  );
};

export default BackgroundLayer;