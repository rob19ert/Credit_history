import React, { useState } from 'react';
import { Key, AlertCircle } from 'lucide-react';

const AuthApp = ({ user, onAuthSuccess, onLogout }) => {
  const [isLogin, setIsLogin] = useState(true);
  const [username, setUsername] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState('');
  const [isLoading, setIsLoading] = useState(false);

  // Если пользователь уже авторизован, показываем профиль
  if (user) {
    return (
      <div className="p-4 flex flex-col items-center justify-center h-full bg-[#d4d0c8]">
        <div className="win2k-panel p-6 max-w-sm w-full text-center shadow-md">
          <div className="flex justify-center mb-4">
            <Key className="w-12 h-12 text-yellow-600" />
          </div>
          <h3 className="font-bold mb-2 text-lg">Авторизация успешна</h3>
          <p className="mb-6 text-sm">Вы вошли как: <strong>{user.username}</strong></p>
          <button className="win2k-button text-lg font-bold w-full py-2 flex items-center justify-center" onClick={onLogout} disabled={isLoading}>
            {isLoading ? 'Выход...' : 'Выйти из аккаунта'}
          </button>
        </div>
      </div>
    );
  }

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');
    
    if (!username || !password) {
      setError('Заполните все поля');
      return;
    }

    if (!isLogin && password.length < 4) {
      setError('Пароль должен содержать минимум 4 символа');
      return;
    }

    setIsLoading(true);
    const endpoint = isLogin ? '/api/auth/login' : '/api/auth/register';
    
    try {
      let body;
      let headers = {};
      
      // FastAPI OAuth2PasswordRequestForm требует x-www-form-urlencoded для логина
      if (isLogin) {
        body = new URLSearchParams();
        body.append('username', username);
        body.append('password', password);
        headers['Content-Type'] = 'application/x-www-form-urlencoded';
      } else {
        body = JSON.stringify({ username, password });
        headers['Content-Type'] = 'application/json';
      }

      const res = await fetch(`http://localhost:8081${endpoint}`, {
        method: 'POST',
        headers,
        body,
        credentials: 'include' // Включаем передачу кук
      });

      const data = await res.json();

      if (!res.ok) {
        throw new Error(data.detail || 'Произошла ошибка при авторизации');
      }

      // Токен теперь устанавливается через Set-Cookie с бэкенда
      onAuthSuccess();

    } catch (err) {
      setError(err.message);
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="p-4 flex flex-col items-center justify-center h-full bg-[#d4d0c8]">
      <div className="win2k-panel p-6 max-w-sm w-full shadow-md">
        <div className="flex items-center gap-3 border-b border-gray-400 pb-2 mb-4 bg-[#0a246a] text-white px-3 py-1">
          <Key className="w-5 h-5 text-yellow-400" />
          <h3 className="font-bold">{isLogin ? 'Вход в систему' : 'Регистрация'}</h3>
        </div>

        {error && (
          <div className="flex items-center gap-2 bg-[#ffcccc] border border-red-500 p-2 mb-4 text-sm text-red-900">
            <AlertCircle className="w-4 h-4 text-red-600 flex-shrink-0" />
            <span>{error}</span>
          </div>
        )}

        <form onSubmit={handleSubmit} className="flex flex-col gap-4">
          <div className="flex flex-col gap-1">
            <label className="text-sm font-bold">Имя пользователя:</label>
            <input 
              type="text" 
              value={username}
              onChange={(e) => setUsername(e.target.value)}
              className="border-2 border-gray-500 p-1 bg-white shadow-inner focus:outline-none focus:bg-blue-50" 
              style={{
                borderTopColor: '#808080', borderLeftColor: '#808080',
                borderBottomColor: '#ffffff', borderRightColor: '#ffffff'
              }}
            />
          </div>
          
          <div className="flex flex-col gap-1">
            <label className="text-sm font-bold">Пароль:</label>
            <input 
              type="password" 
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              className="border-2 border-gray-500 p-1 bg-white shadow-inner focus:outline-none focus:bg-blue-50" 
              style={{
                borderTopColor: '#808080', borderLeftColor: '#808080',
                borderBottomColor: '#ffffff', borderRightColor: '#ffffff'
              }}
            />
          </div>

          <div className="flex justify-between items-center mt-2">
            <button 
              type="button" 
              onClick={() => { setIsLogin(!isLogin); setError(''); }}
              className="text-blue-800 underline text-xs cursor-pointer hover:text-blue-600"
            >
              {isLogin ? 'Регистрация' : 'Уже есть аккаунт?'}
            </button>

            <button 
              type="submit" 
              disabled={isLoading}
              className="win2k-button font-bold min-w-[100px]"
            >
              {isLoading ? 'Подождите...' : (isLogin ? 'Войти' : 'Создать')}
            </button>
          </div>
        </form>
      </div>
    </div>
  );
};

export default AuthApp;
