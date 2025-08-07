
// Matrix Rain Theme - $500B Enterprise Grade
export const MatrixTheme = {
  name: 'Matrix',
  colors: {
    primary: '#00ff00',
    secondary: '#008f00',
    background: '#000000',
    text: '#00ff00',
    accent: '#40ff40'
  },
  effects: {
    rain: true,
    particles: true,
    glow: true,
    scanlines: true
  },
  animations: {
    rainSpeed: 2000,
    glowIntensity: 0.8,
    scanlineOpacity: 0.1
  }
};

export const createMatrixRain = () => {
  const canvas = document.createElement('canvas');
  const ctx = canvas.getContext('2d');
  
  // Matrix rain implementation
  const drops = [];
  const chars = '0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ';
  
  const animate = () => {
    // Clear canvas
    ctx.fillStyle = 'rgba(0, 0, 0, 0.05)';
    ctx.fillRect(0, 0, canvas.width, canvas.height);
    
    // Draw rain
    ctx.fillStyle = '#00ff00';
    ctx.font = '14px monospace';
    
    drops.forEach((drop, i) => {
      const char = chars[Math.floor(Math.random() * chars.length)];
      ctx.fillText(char, drop.x, drop.y);
      
      drop.y += drop.speed;
      if (drop.y > canvas.height) {
        drop.y = 0;
      }
    });
    
    requestAnimationFrame(animate);
  };
  
  animate();
  return canvas;
};
