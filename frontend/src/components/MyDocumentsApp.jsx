import React, { useState, useEffect } from 'react';
import { Folder, FileText, Download, Loader2, ChevronRight, FileDown } from 'lucide-react';

const MyDocumentsApp = ({ user }) => {
  const [documents, setDocuments] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [activeTab, setActiveTab] = useState('all'); // 'all', 'upload', 'summary'

  useEffect(() => {
    if (user) {
      fetchDocuments();
    } else {
      setLoading(false);
    }
  }, [user]);

  const fetchDocuments = async () => {
    setLoading(true);
    try {
      const res = await fetch('http://localhost:8081/api/documents', {
        credentials: 'include'
      });
      if (res.ok) {
        const data = await res.json();
        setDocuments(data);
      } else {
        setError('Не удалось загрузить документы');
      }
    } catch (e) {
      setError('Ошибка при подключении к серверу');
    } finally {
      setLoading(false);
    }
  };

  const handleDownload = async (doc) => {
    try {
      const res = await fetch(`http://localhost:8081/api/documents/${doc.id}`, {
        credentials: 'include'
      });
      if (res.ok) {
        const blob = await res.blob();
        const url = window.URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = doc.filename;
        document.body.appendChild(a);
        a.click();
        a.remove();
      }
    } catch (e) {
      console.error('Download failed', e);
    }
  };

  if (!user) {
    return (
      <div className="flex flex-col items-center justify-center h-full bg-white p-8 text-center">
        <Folder className="w-16 h-16 text-gray-300 mb-4" />
        <h3 className="text-lg font-bold">Доступ ограничен</h3>
        <p className="text-gray-600">Пожалуйста, войдите в систему, чтобы просмотреть свои документы.</p>
      </div>
    );
  }

  const filteredDocs = documents.filter(doc => {
    if (activeTab === 'all') return true;
    return doc.file_type === activeTab;
  });

  return (
    <div className="flex flex-col h-full bg-[#d4d0c8] overflow-hidden">
      {/* Toolbar */}
      <div className="flex gap-1 p-1 bg-[#d4d0c8] border-b border-white shadow-[inset_0_-1px_0_0_#808080]">
        <button 
          onClick={() => setActiveTab('all')}
          className={`px-3 py-1 text-xs border ${activeTab === 'all' ? 'bg-[#c0c0c0] border-[#808080] shadow-[inset_1px_1px_1px_#000]' : 'win2k-btn shadow-[inset_1px_1px_#fff,inset_-1px_-1px_#808080]'}`}
        >
          Все файлы
        </button>
        <button 
          onClick={() => setActiveTab('upload')}
          className={`px-3 py-1 text-xs border ${activeTab === 'upload' ? 'bg-[#c0c0c0] border-[#808080] shadow-[inset_1px_1px_1px_#000]' : 'win2k-btn shadow-[inset_1px_1px_#fff,inset_-1px_-1px_#808080]'}`}
        >
          Загрузки
        </button>
        <button 
          onClick={() => setActiveTab('summary')}
          className={`px-3 py-1 text-xs border ${activeTab === 'summary' ? 'bg-[#c0c0c0] border-[#808080] shadow-[inset_1px_1px_1px_#000]' : 'win2k-btn shadow-[inset_1px_1px_#fff,inset_-1px_-1px_#808080]'}`}
        >
          Отчеты
        </button>
        <div className="flex-1"></div>
        <button onClick={fetchDocuments} className="win2k-btn px-2 py-1">
          <Loader2 className={`w-3 h-3 ${loading ? 'animate-spin' : ''}`} />
        </button>
      </div>

      {/* Explorer Area */}
      <div className="flex-1 bg-white m-1 border border-[#808080] shadow-[inset_1px_1px_#000,1px_1px_#fff] overflow-auto">
        {loading && documents.length === 0 ? (
          <div className="flex items-center justify-center h-full">
            <Loader2 className="w-8 h-8 animate-spin text-blue-800" />
          </div>
        ) : error ? (
          <div className="p-4 text-red-600 text-sm">{error}</div>
        ) : filteredDocs.length === 0 ? (
          <div className="flex flex-col items-center justify-center h-full text-gray-400">
            <Folder className="w-12 h-12 mb-2 opacity-20" />
            <span className="text-xs">Папка пуста</span>
          </div>
        ) : (
          <table className="w-full text-xs text-left border-collapse">
            <thead className="sticky top-0 bg-[#d4d0c8] shadow-[inset_0_-1px_0_0_#808080]">
              <tr>
                <th className="p-1 border-r border-[#808080] font-normal">Имя</th>
                <th className="p-1 border-r border-[#808080] font-normal">Тип</th>
                <th className="p-1 border-r border-[#808080] font-normal">Дата</th>
                <th className="p-1 font-normal">Действие</th>
              </tr>
            </thead>
            <tbody>
              {filteredDocs.map((doc) => (
                <tr key={doc.id} className="hover:bg-blue-800 hover:text-white cursor-default group">
                  <td className="p-1 flex items-center gap-1">
                    {doc.file_type === 'summary' ? (
                      <FileDown className="w-4 h-4 text-blue-600 group-hover:text-blue-200" />
                    ) : (
                      <FileText className="w-4 h-4 text-gray-500 group-hover:text-gray-200" />
                    )}
                    <span className="truncate max-w-[200px]">{doc.filename}</span>
                  </td>
                  <td className="p-1 border-l border-gray-200 group-hover:border-blue-700">
                    {doc.file_type === 'summary' ? 'Итоговый отчет' : 'Исходный файл'}
                  </td>
                  <td className="p-1 border-l border-gray-200 group-hover:border-blue-700">
                    {new Date(doc.created_at).toLocaleString()}
                  </td>
                  <td className="p-1 border-l border-gray-200 group-hover:border-blue-700">
                    <button 
                      onClick={() => handleDownload(doc)}
                      className="flex items-center gap-1 px-2 py-0.5 bg-gray-200 text-black hover:bg-gray-300 border border-gray-400 text-[10px]"
                    >
                      <Download className="w-3 h-3" /> Скачать
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </div>

      {/* Status Bar */}
      <div className="bg-[#d4d0c8] border-t border-white px-2 py-0.5 text-[10px] flex justify-between shadow-[inset_0_1px_0_0_#808080]">
        <span>Объектов: {filteredDocs.length}</span>
        <span>Мои документы</span>
      </div>
    </div>
  );
};

export default MyDocumentsApp;
