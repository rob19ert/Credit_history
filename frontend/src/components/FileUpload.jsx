import React, { useRef } from 'react';

const FileUpload = ({ onUpload }) => {
  const fileInputRef = useRef(null);

  const handleChange = (e) => {
    if (e.target.files && e.target.files.length > 0) {
      onUpload(Array.from(e.target.files));
    }
  };

  return (
    <div className="flex flex-col items-center justify-center h-full w-full bg-[#ffffff] border-2 border-gray-400 p-8 shadow-inner" style={{
      borderTop: '2px solid #808080',
      borderLeft: '2px solid #808080',
      borderRight: '2px solid #ffffff',
      borderBottom: '2px solid #ffffff',
    }}>
      <h2 className="text-xl font-bold mb-8 text-black" style={{ fontFamily: 'Tahoma' }}>
        Загрузка кредитных отчетов (НБКИ, ОКБ, Скоринг Бюро)
      </h2>
      
      <div className="teal-border">
        <button 
          onClick={() => fileInputRef.current.click()} 
          className="win2k-button text-lg font-bold"
        >
          Выбрать файл
        </button>
        <input 
          type="file" 
          ref={fileInputRef}
          className="hidden" 
          multiple 
          accept=".pdf"
          onChange={handleChange} 
        />
      </div>

      <div className="mt-10 text-xs text-gray-700" style={{ fontFamily: 'Tahoma' }}>
        <p className="mb-2">Получить или проверить кредитную историю можно здесь:</p>
        <div className="flex space-x-4">
          <a href="https://scoring.ru" target="_blank" rel="noopener noreferrer" className="text-blue-800 underline">Скоринг бюро</a>
          <a href="https://credistory.ru" target="_blank" rel="noopener noreferrer" className="text-blue-800 underline">Кредистория</a>
          <a href="https://nbki.ru" target="_blank" rel="noopener noreferrer" className="text-blue-800 underline">НБКИ</a>
        </div>
      </div>
    </div>
  );
};

export default FileUpload;
