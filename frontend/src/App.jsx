import React, { useState, useEffect, useRef } from 'react';
import Draggable from 'react-draggable';
import { FileText, Folder, Key, Monitor, Trash2, Globe, Minus, Square, X, Gamepad2 } from 'lucide-react';
import AnalyzerApp from './components/AnalyzerApp';
import AuthApp from './components/AuthApp';
import MyDocumentsApp from './components/MyDocumentsApp';
import DinoGame from './components/DinoGame';

// Initial state of all possible windows
const INITIAL_WINDOWS = {
  analyzer: {
    id: 'analyzer',
    title: 'Анализ кредитных историй',
    icon: FileText,
    component: AnalyzerApp,
    isOpen: false,
    isMinimized: false,
    isMaximized: false,
    zIndex: 10,
  },
  my_documents: {
    id: 'my_documents',
    title: 'Мои документы',
    icon: Folder,
    component: MyDocumentsApp,
    isOpen: false,
    isMinimized: false,
    isMaximized: false,
    zIndex: 10,
  },
  auth: {
    id: 'auth',
    title: 'Вход / Регистрация',
    icon: Key,
    component: AuthApp,
    isOpen: false,
    isMinimized: false,
    isMaximized: false,
    zIndex: 10,
  },
  dino_game: {
    id: 'dino_game',
    title: 'Dino Runner',
    icon: Gamepad2,
    component: DinoGame,
    isOpen: false,
    isMinimized: false,
    isMaximized: false,
    zIndex: 10,
  }
};

const WindowItem = ({ win, bringToFront, toggleMinimize, toggleMaximize, closeApp, currentUser, fetchUser, handleLogout }) => {
  const nodeRef = useRef(null);

  // Уничтожаем компонент (сбрасываем стейт) только если окно полностью закрыто
  if (!win.isOpen) return null;

  const AppIcon = win.icon;
  const AppComponent = win.component;

  const content = (
    <div 
      ref={nodeRef}
      className={`absolute flex flex-col win2k-window ${win.isMaximized ? 'maximized-window' : ''}`}
      style={{ 
        zIndex: win.zIndex,
        display: win.isMinimized ? 'none' : 'flex', // Скрываем визуально, но оставляем в DOM
        ...(win.isMaximized 
          ? {} 
          : { width: '80%', height: '80%' })
      }}
      onClick={() => bringToFront(win.id)}
    >
      {/* Title bar (Drag Handle) */}
      <div className="win2k-titlebar drag-handle cursor-move">
        <div className="flex items-center gap-2">
          <AppIcon className="w-4 h-4 text-white" />
          <span className="win2k-titlebar-text">{win.title}</span>
        </div>
        <div className="win2k-titlebar-buttons">
          <button className="win2k-btn" onClick={(e) => { e.stopPropagation(); toggleMinimize(win.id); }}><Minus size={12}/></button>
          <button className="win2k-btn" onClick={(e) => { e.stopPropagation(); toggleMaximize(win.id); }}><Square size={10}/></button>
          <button className="win2k-btn" onClick={(e) => { e.stopPropagation(); closeApp(win.id); }}><X size={12}/></button>
        </div>
      </div>

      <div className="flex-1 overflow-hidden relative bg-[#d4d0c8]">
        <AppComponent 
          user={currentUser} 
          onAuthSuccess={() => fetchUser()} 
          onLogout={handleLogout} 
        />
      </div>
    </div>
  );

  return (
    <Draggable 
      nodeRef={nodeRef}
      handle=".drag-handle" 
      bounds="parent"
      disabled={win.isMaximized}
      defaultPosition={{ x: 50 + (win.zIndex % 10) * 20, y: 50 + (win.zIndex % 10) * 20 }}
    >
      {content}
    </Draggable>
  );
};

function App() {
  const [windows, setWindows] = useState(INITIAL_WINDOWS);
  const [activeZIndex, setActiveZIndex] = useState(10);
  const [currentUser, setCurrentUser] = useState(null);

  useEffect(() => {
    fetchUser();
  }, []);

  const fetchUser = async () => {
    try {
      const res = await fetch('http://localhost:8081/api/auth/me', {
        credentials: 'include'
      });
      if (res.ok) {
        const data = await res.json();
        setCurrentUser(data);
      } else {
        setCurrentUser(null);
      }
    } catch (e) {
      console.error('Auth check failed', e);
    }
  };

  const handleLogout = async () => {
    try {
      await fetch('http://localhost:8081/api/auth/logout', {
        method: 'POST',
        credentials: 'include'
      });
      setCurrentUser(null);
    } catch (e) {
      console.error('Logout failed', e);
    }
  };

  const bringToFront = (id) => {
    setActiveZIndex(prev => prev + 1);
    setWindows(prev => ({
      ...prev,
      [id]: { ...prev[id], zIndex: activeZIndex + 1, isMinimized: false }
    }));
  };

  const openApp = (id) => {
    setActiveZIndex(prev => prev + 1);
    setWindows(prev => ({
      ...prev,
      [id]: { ...prev[id], isOpen: true, isMinimized: false, zIndex: activeZIndex + 1 }
    }));
  };

  const closeApp = (id) => {
    setWindows(prev => ({ ...prev, [id]: { ...prev[id], isOpen: false } }));
  };

  const toggleMinimize = (id) => {
    setWindows(prev => ({ ...prev, [id]: { ...prev[id], isMinimized: !prev[id].isMinimized } }));
  };

  const toggleMaximize = (id) => {
    setWindows(prev => ({
      ...prev,
      [id]: { ...prev[id], isMaximized: !prev[id].isMaximized, isMinimized: false }
    }));
  };

  // Click on taskbar item
  const handleTaskbarClick = (id) => {
    if (windows[id].isMinimized) {
      bringToFront(id);
    } else if (windows[id].zIndex === Math.max(...Object.values(windows).map(w => w.zIndex))) {
      toggleMinimize(id);
    } else {
      bringToFront(id);
    }
  };

  return (
    <div 
      className="h-screen w-screen relative overflow-hidden"
      style={{ backgroundColor: '#017C7E' }}
    >
      {/* Desktop Icons */}
      <div className="absolute top-0 left-0 p-4 flex flex-col items-start gap-2">
        {/* Mock Icons */}
        <div className="desktop-icon">
          <Monitor className="w-8 h-8 text-white fill-blue-300" />
          <span>Мой компьютер</span>
        </div>
        <div className="desktop-icon">
          <Trash2 className="w-8 h-8 text-white fill-gray-300" />
          <span>Корзина</span>
        </div>
        <div className="desktop-icon">
          <Globe className="w-8 h-8 text-white fill-blue-200" />
          <span>Сетевое окружение</span>
        </div>

        {/* Functional Icons */}
        <div className="desktop-icon" onDoubleClick={() => openApp('my_documents')}>
          <Folder className="w-8 h-8 text-yellow-500 fill-yellow-200" />
          <span>Мои документы</span>
        </div>
        <div className="desktop-icon" onDoubleClick={() => openApp('auth')}>
          <Key className="w-8 h-8 text-yellow-500" />
          <span>{currentUser ? `Профиль (${currentUser.username})` : 'Вход / Регистрация'}</span>
        </div>
        <div className="desktop-icon" onDoubleClick={() => openApp('analyzer')}>
          <FileText className="w-8 h-8 text-white fill-blue-500" />
          <span>Анализ кредитных историй</span>
        </div>
        <div className="desktop-icon" onDoubleClick={() => openApp('dino_game')}>
          <Gamepad2 className="w-8 h-8 text-green-700" />
          <span>Dino Runner</span>
        </div>
      </div>

      {/* Render Windows */}
      {Object.values(windows).map((win) => (
        <WindowItem 
          key={win.id}
          win={win}
          bringToFront={bringToFront}
          toggleMinimize={toggleMinimize}
          toggleMaximize={toggleMaximize}
          closeApp={closeApp}
          currentUser={currentUser}
          fetchUser={fetchUser}
          handleLogout={handleLogout}
        />
      ))}

      {/* Taskbar */}
      <div className="win2k-taskbar flex justify-between z-[9999] relative">
        <div className="flex items-center">
          <button className="win2k-btn win2k-start-btn h-[24px]">
            <span className="text-green-600 mr-1 italic text-lg leading-none" style={{ fontFamily: 'Georgia, serif'}}>Пуск</span>
          </button>
          <div className="w-[2px] h-[22px] bg-gray-400 border-r border-white mx-1"></div>
          
          <div className="flex gap-1 overflow-hidden">
            {Object.values(windows).map(win => {
              if (!win.isOpen) return null;
              const isTopMost = win.zIndex === Math.max(...Object.values(windows).filter(w => w.isOpen).map(w => w.zIndex));
              const TaskbarIcon = win.icon;
              
              return (
                <div 
                  key={win.id}
                  className={`win2k-taskbar-item ${(!win.isMinimized && isTopMost) ? 'active' : ''}`}
                  onClick={() => handleTaskbarClick(win.id)}
                >
                  <TaskbarIcon className={`w-3 h-3 ${win.id === 'my_documents' ? 'text-yellow-600 fill-yellow-200' : 'text-blue-800'}`} />
                  <span className="truncate">{win.title}</span>
                </div>
              );
            })}
          </div>
        </div>
        <div className="win2k-panel h-[24px] flex items-center px-2 text-xs whitespace-nowrap">
          {new Date().toLocaleTimeString([], {hour: '2-digit', minute:'2-digit'})}
        </div>
      </div>
    </div>
  );
}

export default App;
