import React from 'react';

const Loader = () => {
  return (
    <div className="flex flex-col items-center justify-center h-full">
      <div className="win2k-panel p-6 shadow-md border border-gray-400 max-w-sm w-full bg-[#d4d0c8]">
        <h3 className="font-bold mb-4" style={{ fontFamily: 'Tahoma' }}>Подождите...</h3>
        
        <div className="flex flex-col items-center">
          <div className="mb-4 text-sm" style={{ fontFamily: 'Tahoma' }}>
            Анализ кредитного отчета и расчет скоринга...
          </div>
          
          {/* Win2k progress bar */}
          <div className="w-full bg-white border-2 border-gray-500 h-6 p-[2px] shadow-inner relative overflow-hidden flex">
            <div className="h-full bg-[#0a246a] w-1/2 animate-[pulse_1s_ease-in-out_infinite]" />
            <div className="h-full bg-[#0a246a] w-1/4 animate-[pulse_1.5s_ease-in-out_infinite] ml-1" />
          </div>
        </div>
      </div>
    </div>
  );
};

export default Loader;
