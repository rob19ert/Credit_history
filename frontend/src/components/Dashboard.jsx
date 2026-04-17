import React, { useState } from 'react';
import ReactMarkdown from 'react-markdown';
import remarkGfm from 'remark-gfm';

const Dashboard = ({ data }) => {
  const [isDownloading, setIsDownloading] = useState(false);

  if (!data) return null;

  const parsed_data = data.parsed_data || {};
  const scoring_result = data.scoring_result || {};
  const analyzer_result = data.analyzer_result || {};
  const llm_advice = data.llm_advice || "";

  const decision = analyzer_result.chance || scoring_result.decision || "НЕИЗВЕСТНО";
  const stop_factors = analyzer_result.stop_factors || [];

  const handleDownload = async () => {
    setIsDownloading(true);
    try {
      const response = await fetch('http://localhost:8081/generate-pdf', {
        method: 'POST',
        headers: { 
          'Content-Type': 'application/json'
        },
        credentials: 'include',
        body: JSON.stringify({
          parsed_data,
          scoring_result,
          analyzer_result,
          llm_advice: llm_advice || "Рекомендаций нет."
        })
      });

      if (!response.ok) {
        if (response.status === 401) throw new Error('Сессия истекла. Пожалуйста, войдите снова.');
        throw new Error('Ошибка при генерации PDF');
      }

      const blob = await response.blob();
      const url = window.URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = 'Detailed_Credit_Report.pdf';
      document.body.appendChild(a);
      a.click();
      a.remove();
    } catch (error) {
      console.error(error);
      alert('Ошибка при скачивании PDF.');
    } finally {
      setIsDownloading(false);
    }
  };

  const formatCurrency = (num) => new Intl.NumberFormat('ru-RU', { style: 'decimal', maximumFractionDigits: 0 }).format(num || 0) + ' руб.';

  return (
    <div className="w-full h-full flex flex-col space-y-2 text-black bg-[#d4d0c8]">
      
      {/* Top action bar */}
      <div className="flex justify-between items-center bg-[#d4d0c8] py-1">
        <span className="text-sm font-bold ml-2">Результаты анализа:</span>
        <button 
          onClick={handleDownload}
          disabled={isDownloading}
          className="win2k-button text-xs"
        >
          {isDownloading ? 'Генерация...' : 'Скачать PDF'}
        </button>
      </div>

      {/* Main 3 columns layout */}
      <div className="flex-1 grid grid-cols-3 gap-2 overflow-auto">
        
        {/* Column 1: Summary & Metrics */}
        <div className="win2k-panel flex flex-col space-y-4 overflow-auto p-2">
          <h3 className="font-bold border-b border-gray-400 pb-1 mb-2 bg-[#0a246a] text-white px-2">Сводка</h3>
          
          <div className="p-2 border border-gray-400 bg-white text-sm">
            <p><strong>Шанс:</strong> {decision}</p>
            <p><strong>Финальный балл:</strong> {analyzer_result.final_score || parsed_data.credit_score}</p>
            <p><strong>Банковская нагрузка:</strong> {formatCurrency(analyzer_result.total_load)}</p>
            <p><strong>Тишина (мес.):</strong> {analyzer_result.months_silent || 0}</p>
            <p><strong>Недавние запросы:</strong> {analyzer_result.recent_inquiries_count || 0}</p>
            <p><strong>МФО:</strong> {parsed_data.mfo_found ? "ОБНАРУЖЕНЫ (Риск!)" : "Нет"}</p>
          </div>

          <h3 className="font-bold border-b border-gray-400 pb-1 mt-4 mb-2 bg-[#0a246a] text-white px-2">Стоп-факторы</h3>
          <div className="p-2 border border-gray-400 bg-[#ffcccc] text-sm">
            {stop_factors.length > 0 ? (
              <ul className="list-disc pl-4 text-red-800">
                {stop_factors.map((sf, i) => <li key={i}>{sf}</li>)}
              </ul>
            ) : (
              <span className="text-gray-600">Стоп-факторов не обнаружено.</span>
            )}
          </div>

          <h3 className="font-bold border-b border-gray-400 pb-1 mt-4 mb-2 bg-[#0a246a] text-white px-2">Просрочки</h3>
          <div className="p-2 border border-gray-400 bg-white text-sm">
            <p><strong>Сумма за 6 мес:</strong> {formatCurrency(analyzer_result.overdue_details?.sum_6m)}</p>
            <p><strong>Дней за 6 мес:</strong> {analyzer_result.overdue_details?.days_6m} дн.</p>
            <div className="mt-2 text-xs">
              <p className="font-bold">Динамика:</p>
              <div className="flex flex-wrap gap-1 mt-1">
                {analyzer_result.overdue_details?.dynamics?.length > 0 ? 
                  analyzer_result.overdue_details.dynamics.map((d, i) => (
                    <span key={i} className="border border-red-500 bg-red-100 px-1">{d}</span>
                  )) : <span>Нет</span>}
              </div>
            </div>
          </div>
        </div>

        {/* Column 2: Credits Data */}
        <div className="win2k-panel flex flex-col overflow-auto p-2">
          <h3 className="font-bold border-b border-gray-400 pb-1 mb-2 bg-[#0a246a] text-white px-2">Активные кредиты</h3>
          <div className="overflow-x-auto text-xs bg-white border border-gray-400 h-full p-1">
            <table className="w-full text-left border-collapse">
              <thead>
                <tr className="bg-[#d4d0c8] border-b border-gray-400">
                  <th className="p-1 border-r border-gray-400">Кредитор</th>
                  <th className="p-1 border-r border-gray-400">Тип</th>
                  <th className="p-1 border-r border-gray-400">Платеж</th>
                </tr>
              </thead>
              <tbody>
                {analyzer_result.active_credits_info?.map((c, i) => (
                  <tr key={i} className="border-b border-gray-200 hover:bg-blue-100">
                    <td className="p-1 border-r border-gray-200">{c.bank}</td>
                    <td className="p-1 border-r border-gray-200">{c.type}</td>
                    <td className="p-1">{formatCurrency(c.payment)}</td>
                  </tr>
                ))}
                {(!analyzer_result.active_credits_info || analyzer_result.active_credits_info.length === 0) && (
                  <tr><td colSpan="3" className="p-2 text-center">Нет активных кредитов</td></tr>
                )}
              </tbody>
            </table>
          </div>

          <h3 className="font-bold border-b border-gray-400 pb-1 mt-4 mb-2 bg-[#0a246a] text-white px-2">Закрытые (последние)</h3>
          <div className="bg-white border border-gray-400 p-1 text-xs max-h-40 overflow-y-auto">
            {analyzer_result.closed_credits?.map((c, i) => (
              <div key={i} className="flex justify-between border-b border-gray-200 p-1">
                <span className="truncate mr-2">{c.bank}</span>
                <span>{formatCurrency(c.amount)}</span>
              </div>
            ))}
             {(!analyzer_result.closed_credits || analyzer_result.closed_credits.length === 0) && (
                <div className="p-2 text-center">Нет закрытых кредитов</div>
             )}
          </div>
        </div>

        {/* Column 3: AI Advice */}
        <div className="win2k-panel flex flex-col p-2">
          <h3 className="font-bold border-b border-gray-400 pb-1 mb-2 bg-[#0a246a] text-white px-2 flex justify-between">
            <span>Резюме ИИ</span>
            <span className="text-[10px] text-gray-300">Ollama Llama3</span>
          </h3>
          <div className="flex-1 bg-black text-[#00ff00] p-4 border-2 border-gray-500 overflow-auto text-sm" style={{ fontFamily: 'DigitalPixel, Courier New, monospace' }}>
            {llm_advice ? (
              <ReactMarkdown remarkPlugins={[remarkGfm]}>{llm_advice}</ReactMarkdown>
            ) : (
              <div className="animate-pulse">Ожидание ответа... _</div>
            )}
          </div>
        </div>

      </div>
    </div>
  );
};

export default Dashboard;
