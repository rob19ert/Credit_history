import React, { useRef, useEffect, useState } from 'react';

const DinoGame = () => {
  const canvasRef = useRef(null);
  const [gameState, setGameState] = useState('start'); // 'start', 'playing', 'gameover'
  const [score, setScore] = useState(0);

  // Основной игровой цикл
  useEffect(() => {
    const canvas = canvasRef.current;
    const ctx = canvas.getContext('2d');
    let animationFrameId;

    if (gameState === 'start') {
      ctx.fillStyle = '#f7f7f7';
      ctx.fillRect(0, 0, canvas.width, canvas.height);
      ctx.fillStyle = '#333';
      ctx.font = 'bold 20px Courier New';
      ctx.fillText('Нажмите ПРОБЕЛ для старта', 140, 100);
      return;
    }

    if (gameState === 'gameover') {
      ctx.fillStyle = 'rgba(0,0,0,0.1)';
      ctx.fillRect(0, 0, canvas.width, canvas.height);
      ctx.fillStyle = 'red';
      ctx.font = 'bold 30px Courier New';
      ctx.fillText('GAME OVER', 220, 90);
      ctx.fillStyle = '#333';
      ctx.font = '16px Courier New';
      ctx.fillText('Нажмите ПРОБЕЛ, чтобы начать заново', 120, 130);
      return;
    }

    // Игровые переменные
    let dino = { x: 50, y: 150, width: 30, height: 30, dy: 0, jumpForce: 11, grounded: false };
    let gravity = 0.6;
    let obstacles = [];
    let frameCount = 0;
    let currentScore = 0;
    let gameSpeed = 5;

    const handleKeyDown = (e) => {
      if (e.code === 'Space' || e.code === 'ArrowUp') {
        e.preventDefault();
        if (dino.grounded) {
          dino.dy = -dino.jumpForce;
          dino.grounded = false;
        }
      }
    };

    window.addEventListener('keydown', handleKeyDown);

    const drawDino = () => {
      ctx.fillStyle = '#0a246a'; // Синий цвет как в заголовках окон
      ctx.fillRect(dino.x, dino.y, dino.width, dino.height);
      // Глазик
      ctx.fillStyle = 'white';
      ctx.fillRect(dino.x + 20, dino.y + 5, 4, 4);
    };

    const drawObstacles = () => {
      ctx.fillStyle = '#008000'; // Зеленый кактус
      obstacles.forEach(obs => {
        ctx.fillRect(obs.x, obs.y, obs.width, obs.height);
      });
    };

    const update = () => {
      // Физика прыжка
      dino.dy += gravity;
      dino.y += dino.dy;

      // Столкновение с землей
      if (dino.y + dino.height >= 150) {
        dino.y = 150 - dino.height;
        dino.dy = 0;
        dino.grounded = true;
      }

      // Генерация препятствий
      if (frameCount % Math.floor(Math.random() * 60 + 50) === 0) {
        let obsHeight = Math.random() > 0.5 ? 30 : 45;
        obstacles.push({ x: canvas.width, y: 150 - obsHeight, width: 20, height: obsHeight });
      }

      // Движение препятствий
      obstacles.forEach(obs => {
        obs.x -= gameSpeed;
      });

      // Удаление пройденных препятствий и увеличение счета
      if (obstacles.length > 0 && obstacles[0].x < -50) {
        obstacles.shift();
        currentScore += 10;
        setScore(currentScore);
        if (currentScore % 100 === 0) gameSpeed += 0.5; // Ускорение игры
      }

      // Проверка столкновений
      for (let obs of obstacles) {
        if (
          dino.x < obs.x + obs.width &&
          dino.x + dino.width > obs.x &&
          dino.y < obs.y + obs.height &&
          dino.y + dino.height > obs.y
        ) {
          setGameState('gameover');
          return;
        }
      }

      frameCount++;
    };

    const draw = () => {
      ctx.clearRect(0, 0, canvas.width, canvas.height);

      // Земля
      ctx.beginPath();
      ctx.moveTo(0, 150);
      ctx.lineTo(canvas.width, 150);
      ctx.strokeStyle = '#808080';
      ctx.lineWidth = 2;
      ctx.stroke();

      drawDino();
      drawObstacles();

      // Счет
      ctx.fillStyle = '#333';
      ctx.font = 'bold 16px Courier New';
      ctx.fillText(`Счет: ${currentScore}`, 480, 30);
    };

    const loop = () => {
      update();
      if (gameState === 'playing') {
        draw();
        animationFrameId = requestAnimationFrame(loop);
      }
    };

    loop();

    return () => {
      window.removeEventListener('keydown', handleKeyDown);
      cancelAnimationFrame(animationFrameId);
    };
  }, [gameState]);

  // Глобальный слушатель для старта/рестарта
  useEffect(() => {
    const handleGlobalKey = (e) => {
      if (e.code === 'Space') {
        if (gameState === 'start' || gameState === 'gameover') {
          e.preventDefault();
          setScore(0);
          setGameState('playing');
        }
      }
    };
    window.addEventListener('keydown', handleGlobalKey);
    return () => window.removeEventListener('keydown', handleGlobalKey);
  }, [gameState]);

  return (
    <div className="flex flex-col items-center justify-center h-full bg-[#d4d0c8]">
      <div className="win2k-panel p-4 shadow-md bg-white flex flex-col items-center">
        <h2 className="font-bold text-lg mb-4" style={{ fontFamily: 'Georgia, serif' }}>Dinosaur Runner</h2>
        <div className="border-2 border-gray-500 shadow-inner bg-gray-50 p-1" style={{ borderTopColor: '#808080', borderLeftColor: '#808080', borderBottomColor: '#fff', borderRightColor: '#fff' }}>
          <canvas ref={canvasRef} width={600} height={200} className="bg-white" />
        </div>
        <div className="mt-4 text-xs bg-[#ffffcc] border border-[#e5e500] p-2 flex items-center gap-2">
          <span>Управление: </span>
          <kbd className="bg-white px-2 py-0.5 border border-gray-400 shadow-[1px_1px_0_#000]">Пробел</kbd> 
          <span>или</span>
          <kbd className="bg-white px-2 py-0.5 border border-gray-400 shadow-[1px_1px_0_#000]">Стрелка Вверх</kbd>
        </div>
      </div>
    </div>
  );
};

export default DinoGame;