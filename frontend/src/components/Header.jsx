import React from 'react';
import { User, Sun, Moon, Search } from 'lucide-react';

// Thêm prop: isViewing (để biết có đang xem nhân vật không)
const Header = ({ lang, setLang, darkMode, setDarkMode, onGoHome, isViewing }) => {
  
  // LOGIC MỚI: Nếu đang DarkMode HOẶC Đang xem nhân vật (isViewing) -> Chữ màu Trắng
  // Ngược lại (LightMode và đang ở màn hình chờ) -> Chữ màu Xanh
  const isDarkText = !darkMode && !isViewing;
  const textColor = isDarkText ? 'text-[#1e3932]' : 'text-white'; 
  
  const navLinkStyle = `text-xs md:text-sm font-bold tracking-[0.15em] uppercase hover:opacity-70 transition-opacity cursor-pointer ${textColor}`;
  const borderColor = isDarkText ? 'border-black/20' : 'border-white/20';

  return (
    <header className="fixed top-0 left-0 right-0 z-50 transition-all duration-300">
      <div className="w-full max-w-[1800px] mx-auto px-8 md:px-32 h-28 flex items-center justify-between">
        
        {/* --- LEFT: LOGO & NAV --- */}
        <div className="flex items-center gap-16"> 
          <div onClick={onGoHome} className="flex items-center gap-4 cursor-pointer group">
            <div className={`w-12 h-12 rounded-full flex items-center justify-center font-black text-xl shadow-lg transition-transform group-hover:scale-110
              ${isDarkText ? 'bg-[#006241] text-white' : 'bg-white text-[#006241]'}`} // Đảo màu logo cho nổi
            >
              Y
            </div>
            <div className="hidden md:block">
              <h1 className={`font-black text-lg tracking-tighter leading-none ${textColor} drop-shadow-md`}>
                YUI SYSTEM
              </h1>
              <span className={`text-[10px] font-medium tracking-[0.3em] opacity-80 ${textColor}`}>
                COGNITIVE
              </span>
            </div>
          </div>

          <nav className="hidden lg:flex items-center gap-10">
            <a onClick={onGoHome} className={`${navLinkStyle} drop-shadow-md`}>Menu</a>
            <a className={`${navLinkStyle} drop-shadow-md`}>Rewards</a>
            <a className={`${navLinkStyle} drop-shadow-md`}>Section</a>
          </nav>
        </div>

        {/* --- RIGHT: UTILS --- */}
        <div className="flex items-center gap-8">
          <div className={`hidden md:flex items-center gap-3 border-b ${borderColor} pb-2 w-64 lg:w-80 transition-all focus-within:w-96`}>
            <Search size={18} className={`opacity-80 ${textColor}`} />
            <input 
              type="text" 
              placeholder="Type to search..." 
              className={`bg-transparent border-none outline-none text-xs font-medium tracking-wider w-full placeholder:opacity-50 ${textColor}`}
            />
          </div>

          <div className="flex items-center gap-5">
            <button onClick={() => setLang(l => l === 'vi' ? 'en' : 'vi')} className={`font-bold text-xs ${textColor} hover:opacity-70 drop-shadow-md`}>
              {lang === 'vi' ? 'VN' : 'EN'}
            </button>
            
            <button onClick={() => setDarkMode(d => !d)} className={`transition-transform hover:rotate-180 ${textColor} drop-shadow-md`}>
              {darkMode ? <Sun size={20} /> : <Moon size={20} />}
            </button>

            <div className={`w-10 h-10 rounded-full flex items-center justify-center shadow-md cursor-pointer hover:scale-105 transition-all
               ${isDarkText ? 'bg-gray-200 text-gray-700' : 'bg-white/20 text-white'}`}
            >
              <User size={20} />
            </div>
          </div>
        </div>
      </div>
    </header>
  );
};

export default Header;