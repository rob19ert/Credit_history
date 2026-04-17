import React, { useState } from 'react';
import FileUpload from './FileUpload';
import Loader from './Loader';
import Dashboard from './Dashboard';

const AnalyzerApp = ({ user }) => {
  const [status, setStatus] = useState('idle'); 
  const [data, setData] = useState(null);
  const [advice, setAdvice] = useState('');
  const [errorMessage, setErrorMessage] = useState('');

  const handleUpload = async (files) => {
    if (!user) {
      setErrorMessage('Пожалуйста, войдите в систему, чтобы загружать отчеты.');
      setStatus('error');
      return;
    }

    setStatus('uploading');
    setErrorMessage('');
    setAdvice('');

    const formData = new FormData();
    files.forEach((file) => formData.append('files', file));

    try {
      const response = await fetch('http://localhost:8081/upload', {
        method: 'POST',
        body: formData,
        credentials: 'include'
      });

      if (!response.ok) {
        if (response.status === 401) throw new Error('Сессия истекла. Пожалуйста, войдите снова.');
        throw new Error(`Ошибка сервера: ${response.status}`);
      }
      const result = await response.json();
      
      setData(result);
      setStatus('success');

      startStreamingAdvice(result.parsed_data, result.scoring_result, result.analyzer_result);

    } catch (error) {
      console.error(error);
      setErrorMessage(error.message || 'Ошибка загрузки.');
      setStatus('error');
    }
  };

  const startStreamingAdvice = async (parsed_data, scoring_result, analyzer_result) => {
    try {
      const response = await fetch('http://localhost:8081/stream-advice', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ parsed_data, scoring_result, analyzer_result }),
      });

      const reader = response.body.getReader();
      const decoder = new TextDecoder();
      
      let fullText = '';
      while (true) {
        const { done, value } = await reader.read();
        if (done) break;
        
        const chunk = decoder.decode(value, { stream: true });
        fullText += chunk;
        setAdvice(fullText);
      }
    } catch (err) {
      console.error("Ошибка стриминга:", err);
      setAdvice("Не удалось получить рекомендации от ИИ.");
    }
  };

  const handleReset = () => {
    setStatus('idle');
    setData(null);
    setAdvice('');
  };

  return (
    <div className="flex flex-col h-full w-full">
      {/* Menu bar */}
      <div className="bg-[#d4d0c8] flex text-xs px-2 py-1 gap-4 border-b border-gray-400">
        <span className="cursor-default hover:bg-blue-600 hover:text-white px-1">Файл</span>
        <span className="cursor-default hover:bg-blue-600 hover:text-white px-1" onClick={handleReset}>Новый отчет</span>
        <span className="cursor-default hover:bg-blue-600 hover:text-white px-1">Справка</span>
      </div>

      {/* Content Area */}
      <div className="flex-1 bg-[#d4d0c8] p-4 overflow-auto">
        {status === 'idle' && <FileUpload onUpload={handleUpload} />}
        {status === 'uploading' && <Loader />}
        {status === 'error' && (
          <div className="win2k-panel p-4 text-center mt-10 max-w-md mx-auto">
            <h3 className="text-lg font-bold text-red-600 mb-2">Ошибка</h3>
            <p className="mb-4 text-sm">{errorMessage}</p>
            <button onClick={handleReset} className="win2k-button">OK</button>
          </div>
        )}
        {status === 'success' && data && <Dashboard data={{...data, llm_advice: advice}} />}
      </div>
    </div>
  );
};

export default AnalyzerApp;
