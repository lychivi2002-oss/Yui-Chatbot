import React from 'react';
import { motion } from 'framer-motion';

// Hiệu ứng gợn sóng khi hover
const HoverRipple = () => (
  <motion.div
    className="absolute inset-0 rounded-[35px] pointer-events-none z-0"
    initial={{ opacity: 0, scale: 0.8 }}
    whileHover={{ opacity: 1, scale: 1.2 }}
    transition={{ duration: 0.6, ease: "easeOut" }}
  >
    <div className="w-full h-full bg-gradient-to-tr from-white/0 via-white/20 to-white/0 opacity-50 blur-xl" />
  </motion.div>
);

const CharacterCard = ({ id, data, isSelected, onClick, darkMode }) => {
  const { isLocked, title, imageSrc } = data; // Không cần lấy details nữa

  const handleInteraction = () => {
    if (!isLocked) {
      onClick(id);
    }
  };

  const cardVariants = {
    selected: { 
      scale: 1.1, 
      y: 0, 
      // Khi chọn: Mất viền, mất nền để ảnh lơ lửng
      backgroundColor: 'rgba(255, 255, 255, 0)', 
      borderColor: 'rgba(255,255,255,0)',
      boxShadow: 'none',
      zIndex: 20
    },
    idle: { 
      scale: 1, 
      y: 0,
      // Khi chưa chọn: Có nền mờ, có viền để tạo cảm giác "Thẻ bài"
      backgroundColor: darkMode ? 'rgba(30,30,35,0.6)' : 'rgba(255,255,255,0.6)',
      borderColor: darkMode ? 'rgba(255,255,255,0.05)' : 'rgba(255,255,255,0.4)',
      boxShadow: '0px 10px 30px -10px rgba(0,0,0,0.05)',
      zIndex: 10
    }
  };

  return (
    <motion.div
      layout
      onClick={handleInteraction}
      variants={cardVariants}
      animate={isSelected ? "selected" : "idle"}
      whileHover={!isLocked && !isSelected ? { y: -10, backgroundColor: darkMode ? 'rgba(40,40,45,0.8)' : 'rgba(255,255,255,0.9)' } : {}}
      // p-0: Bỏ padding để ảnh tràn viền luôn nếu muốn, hoặc p-2 để có viền nhỏ
      className={`relative w-[260px] h-[400px] rounded-[35px] border backdrop-blur-md p-3 cursor-pointer flex items-center justify-center transition-colors duration-500 overflow-hidden
        ${isLocked ? 'cursor-not-allowed opacity-50 grayscale' : ''}
      `}
    >
      {!isSelected && !isLocked && <HoverRipple />}

      {/* VÙNG ẢNH: Chiếm trọn thẻ */}
      <div className="w-full h-full rounded-[25px] overflow-hidden relative z-10 flex items-center justify-center">
        {isLocked ? (
          <span className="text-6xl font-thin text-gray-400/30">?</span>
        ) : (
          <motion.img 
            src={imageSrc} 
            alt={title}
            // object-cover: Ảnh sẽ tràn đầy khung thẻ, cắt bớt phần thừa (giống thẻ bài thật)
            // Nếu muốn thấy toàn thân nhân vật mà không bị cắt thì đổi thành object-contain
            className="w-full h-full object-cover" 
            animate={{ scale: isSelected ? 1.05 : 1 }} 
            transition={{ duration: 0.6 }}
          />
        )}
      </div>

      {/* KHÔNG CÒN BẤT CỨ DÒNG CHỮ NÀO Ở ĐÂY */}

    </motion.div>
  );
};

export default CharacterCard;