from flask import Flask, render_template_string
import webbrowser
from threading import Timer

app = Flask(__name__)

HTML_CONTENT = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Magic Button</title>
    <style>
        :root {
            --primary: #6366f1;
            --primary-hover: #4f46e5;
            --bg: #0f172a;
            --surface: #1e293b;
            --text: #f8fafc;
        }

        body {
            margin: 0;
            height: 100vh;
            display: flex;
            justify-content: center;
            align-items: center;
            background: radial-gradient(circle at center, #1e293b 0%, #0f172a 100%);
            font-family: 'Inter', system-ui, -apple-system, sans-serif;
            overflow: hidden;
            color: var(--text);
        }

        .container {
            text-align: center;
            position: relative;
            z-index: 10;
        }

        h1 {
            font-weight: 300;
            letter-spacing: -1px;
            margin-bottom: 2rem;
            background: linear-gradient(to right, #fff, #94a3b8);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            opacity: 0;
            animation: fadeIn 1s ease-out forwards;
        }

        @keyframes fadeIn {
            from { opacity: 0; transform: translateY(20px); }
            to { opacity: 1; transform: translateY(0); }
        }

        .magic-btn {
            position: relative;
            padding: 1rem 3rem;
            font-size: 1.25rem;
            border: none;
            border-radius: 9999px;
            background: linear-gradient(135deg, var(--primary), var(--primary-hover));
            color: white;
            cursor: pointer;
            box-shadow: 0 10px 25px -5px rgba(99, 102, 241, 0.4);
            transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
            overflow: hidden;
            font-weight: 500;
            letter-spacing: 0.5px;
        }

        .magic-btn::before {
            content: '';
            position: absolute;
            top: 0;
            left: 0;
            width: 100%;
            height: 100%;
            background: linear-gradient(rgba(255,255,255,0.2), transparent);
            opacity: 0;
            transition: opacity 0.3s;
        }

        .magic-btn:hover {
            transform: translateY(-2px);
            box-shadow: 0 20px 35px -5px rgba(99, 102, 241, 0.5);
        }

        .magic-btn:hover::before {
            opacity: 1;
        }

        .magic-btn:active {
            transform: translateY(0);
        }

        /* Particle Container */
        #particles {
            position: fixed;
            top: 0;
            left: 0;
            width: 100%;
            height: 100%;
            pointer-events: none;
            z-index: 5;
        }
        
        .particle {
            position: absolute;
            border-radius: 50%;
            background: white;
            pointer-events: none;
        }
    </style>
</head>
<body>
    <div id="particles"></div>

    <div class="container">
        <h1>Experience Motion</h1>
        <button class="magic-btn" onclick="animateParticles(event)">Click Me</button>
    </div>

    <script>
        function animateParticles(e) {
            const btn = e.target;
            const rect = btn.getBoundingClientRect();
            const centerX = rect.left + rect.width / 2;
            const centerY = rect.top + rect.height / 2;
            
            const colors = ['#6366f1', '#a855f7', '#ec4899', '#ffffff'];
            const particleCount = 40;
            
            for (let i = 0; i < particleCount; i++) {
                createParticle(centerX, centerY, colors);
            }
            
            // Button ripple effect
            const ripple = document.createElement('div');
            ripple.style.position = 'absolute';
            ripple.style.width = '100%';
            ripple.style.height = '100%';
            ripple.style.top = '0';
            ripple.style.left = '0';
            ripple.style.borderRadius = '9999px';
            ripple.style.border = '2px solid rgba(255,255,255,0.5)';
            ripple.style.transform = 'scale(1)';
            ripple.style.opacity = '1';
            ripple.style.transition = 'all 0.6s cubic-bezier(0, 0, 0.2, 1)';
            
            btn.appendChild(ripple);
            
            requestAnimationFrame(() => {
                ripple.style.transform = 'scale(2)';
                ripple.style.opacity = '0';
            });
            
            setTimeout(() => ripple.remove(), 600);
        }

        function createParticle(x, y, colors) {
            const particle = document.createElement('div');
            particle.classList.add('particle');
            document.getElementById('particles').appendChild(particle);
            
            const size = Math.random() * 8 + 4;
            const color = colors[Math.floor(Math.random() * colors.length)];
            
            particle.style.width = `${size}px`;
            particle.style.height = `${size}px`;
            particle.style.background = color;
            particle.style.left = `${x}px`;
            particle.style.top = `${y}px`;
            
            // Random direction
            const angle = Math.random() * Math.PI * 2;
            const velocity = Math.random() * 150 + 100;
            const tx = Math.cos(angle) * velocity;
            const ty = Math.sin(angle) * velocity;
            
            const animation = particle.animate([
                { transform: 'translate(-50%, -50%) scale(1)', opacity: 1 },
                { transform: `translate(calc(-50% + ${tx}px), calc(-50% + ${ty}px)) scale(0)`, opacity: 0 }
            ], {
                duration: Math.random() * 1000 + 500,
                easing: 'cubic-bezier(0, .9, .57, 1)',
            });
            
            animation.onfinish = () => particle.remove();
        }
    </script>
</body>
</html>
"""

@app.route('/')
def home():
    return render_template_string(HTML_CONTENT)

def open_browser():
    webbrowser.open_new('http://127.0.0.1:5000/')

if __name__ == '__main__':
    Timer(1, open_browser).start()
    app.run(port=5000)
