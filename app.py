from flask import Flask, render_template_string, request, jsonify, send_file
from diffusers import StableDiffusionPipeline
import torch
import uuid
import os
import json
from datetime import datetime
from PIL import Image, ImageEnhance, ImageFilter
import random
import base64
from io import BytesIO

app = Flask(__name__)

# Your Hugging Face token - use environment variable for security
HF_TOKEN = os.getenv("HF_TOKEN")


# History file
HISTORY_FILE = "generation_history.json"

# Load history
def load_history():
    if os.path.exists(HISTORY_FILE):
        try:
            with open(HISTORY_FILE, 'r') as f:
                return json.load(f)
        except:
            return []
    return []

# Save history
def save_history(history):
    with open(HISTORY_FILE, 'w') as f:
        json.dump(history, f, indent=2)

# Prompt suggestions
PROMPT_SUGGESTIONS = [
    "A young woman with long brown hair, blue eyes, fair skin, wearing a red dress",
    "A middle-aged man with short black hair, brown eyes, beard, wearing a suit",
    "An elderly woman with silver hair, green eyes, warm smile, wearing glasses",
    "A young man with curly blonde hair, blue eyes, athletic build, casual clothing",
    "A woman with short red hair, hazel eyes, freckles, wearing a white blouse",
    "A man with dark skin, short hair, brown eyes, professional appearance",
    "A person with long black hair, dark eyes, traditional clothing, elegant pose",
    "A young adult with purple hair, green eyes, modern style, confident expression"
]

# Set device
device = "cuda" if torch.cuda.is_available() else "cpu"
print(f"Loading Stable Diffusion on {device}... This may take a few minutes.")

# Load pipeline (first run will download weights)
pipe = StableDiffusionPipeline.from_pretrained(
    "runwayml/stable-diffusion-v1-5",
    use_auth_token=HF_TOKEN,
    torch_dtype=torch.float16 if device == "cuda" else torch.float32
)
pipe.to(device)
print("Model loaded successfully!")

# HTML template
HTML_PAGE = """
<!doctype html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Text-to-Image Generator - Stable Diffusion</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }
        
        :root {
            --primary-blue: #1a73e8;
            --primary-dark: #0d47a1;
            --secondary-blue: #4285f4;
            --accent-blue: #64b5f6;
            --light-blue: #e3f2fd;
            --white: #ffffff;
            --light-gray: #f8f9fa;
            --medium-gray: #e8eaed;
            --dark-gray: #5f6368;
            --text-primary: #202124;
            --text-secondary: #5f6368;
            --success: #34a853;
            --shadow-light: rgba(0, 0, 0, 0.08);
            --shadow-medium: rgba(0, 0, 0, 0.12);
            --shadow-heavy: rgba(0, 0, 0, 0.16);
        }
        
        body {
            font-family: 'Google Sans', 'Segoe UI', Roboto, sans-serif;
            background: linear-gradient(135deg, var(--light-blue) 0%, var(--white) 100%);
            min-height: 100vh;
            color: var(--text-primary);
            overflow-x: hidden;
        }
        
        .app-container {
            display: flex;
            min-height: 100vh;
        }
        
        .main-content {
            flex: 1;
            padding: 0;
            max-width: 100%;
        }
        
        .header {
            background: linear-gradient(135deg, var(--primary-blue) 0%, var(--primary-dark) 100%);
            color: var(--white);
            padding: 2rem 3rem;
            position: relative;
            overflow: hidden;
        }
        
        .header::before {
            content: '';
            position: absolute;
            top: 0;
            left: 0;
            right: 0;
            bottom: 0;
            background: url('data:image/svg+xml,<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100"><defs><pattern id="grid" width="10" height="10" patternUnits="userSpaceOnUse"><path d="M 10 0 L 0 0 0 10" fill="none" stroke="rgba(255,255,255,0.1)" stroke-width="0.5"/></pattern></defs><rect width="100" height="100" fill="url(%23grid)"/></svg>');
            opacity: 0.3;
        }
        
        .header-content {
            position: relative;
            z-index: 1;
        }
        
        .header h1 {
            font-size: 2.8rem;
            font-weight: 400;
            margin-bottom: 0.5rem;
            letter-spacing: -0.5px;
        }
        
        .header p {
            font-size: 1.2rem;
            opacity: 0.9;
            font-weight: 300;
            max-width: 600px;
            line-height: 1.6;
        }
        
        .content-area {
            padding: 3rem;
            max-width: 800px;
            margin: 0 auto;
        }
        
        .input-section {
            background: var(--white);
            border-radius: 20px;
            padding: 2.5rem;
            box-shadow: 0 8px 32px var(--shadow-light);
            border: 1px solid var(--medium-gray);
            margin-bottom: 2rem;
        }
        
        .input-section h2 {
            color: var(--text-primary);
            margin-bottom: 1.5rem;
            font-size: 1.6rem;
            font-weight: 500;
            text-align: center;
        }
        
        .input-group {
            display: flex;
            flex-direction: column;
            gap: 1.5rem;
        }
        
        .text-input-container {
            position: relative;
        }
        
        input[type="text"] {
            width: 100%;
            padding: 1.2rem 1.5rem;
            border: 2px solid var(--medium-gray);
            border-radius: 12px;
            font-size: 1rem;
            outline: none;
            transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
            background: var(--white);
            color: var(--text-primary);
            font-family: inherit;
        }
        
        input[type="text"]:focus {
            border-color: var(--primary-blue);
            box-shadow: 0 0 0 4px rgba(26, 115, 232, 0.1);
            transform: translateY(-1px);
        }
        
        input[type="text"]::placeholder {
            color: var(--text-secondary);
            opacity: 0.7;
        }
        
        .generate-btn {
            background: linear-gradient(135deg, var(--primary-blue) 0%, var(--secondary-blue) 100%);
            color: var(--white);
            border: none;
            padding: 1.2rem 2.5rem;
            border-radius: 12px;
            font-size: 1.1rem;
            font-weight: 500;
            cursor: pointer;
            transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
            font-family: inherit;
            position: relative;
            overflow: hidden;
            display: flex;
            align-items: center;
            justify-content: center;
            gap: 0.5rem;
            min-height: 56px;
        }
        
        .generate-btn::before {
            content: '';
            position: absolute;
            top: 0;
            left: -100%;
            width: 100%;
            height: 100%;
            background: linear-gradient(90deg, transparent, rgba(255,255,255,0.2), transparent);
            transition: left 0.5s;
        }
        
        .generate-btn:hover::before {
            left: 100%;
        }
        
        .generate-btn:hover {
            transform: translateY(-2px);
            box-shadow: 0 12px 24px rgba(26, 115, 232, 0.3);
        }
        
        .generate-btn:active {
            transform: translateY(0);
        }
        
        .generate-btn:disabled {
            opacity: 0.7;
            cursor: not-allowed;
            transform: none;
        }
        
        .loading-section {
            display: none;
            text-align: center;
            padding: 3rem;
            background: var(--white);
            border-radius: 20px;
            box-shadow: 0 8px 32px var(--shadow-light);
            border: 1px solid var(--medium-gray);
            margin-bottom: 2rem;
        }
        
        .loading-section.show {
            display: block;
        }
        
        .loading-spinner {
            width: 60px;
            height: 60px;
            border: 4px solid var(--light-gray);
            border-top: 4px solid var(--primary-blue);
            border-radius: 50%;
            animation: spin 1s linear infinite;
            margin: 0 auto 1.5rem;
        }
        
        @keyframes spin {
            0% { transform: rotate(0deg); }
            100% { transform: rotate(360deg); }
        }
        
        .loading-text {
            color: var(--text-secondary);
            font-size: 1.1rem;
            margin-bottom: 1rem;
        }
        
        .progress-bar {
            width: 100%;
            height: 4px;
            background: var(--light-gray);
            border-radius: 2px;
            overflow: hidden;
            margin-top: 1rem;
        }
        
        .progress-fill {
            height: 100%;
            background: linear-gradient(90deg, var(--primary-blue), var(--accent-blue));
            border-radius: 2px;
            animation: progress 2s ease-in-out infinite;
        }
        
        @keyframes progress {
            0% { width: 0%; }
            50% { width: 70%; }
            100% { width: 100%; }
        }
        
        .result-section {
            background: var(--white);
            border-radius: 20px;
            padding: 2.5rem;
            box-shadow: 0 8px 32px var(--shadow-light);
            border: 1px solid var(--medium-gray);
            text-align: center;
        }
        
        .result-section h3 {
            color: var(--text-primary);
            margin-bottom: 1.5rem;
            font-size: 1.5rem;
            font-weight: 500;
        }
        
        .generated-image {
            max-width: 100%;
            border-radius: 16px;
            box-shadow: 0 12px 32px var(--shadow-medium);
            transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
            cursor: pointer;
        }
        
        .generated-image:hover {
            transform: scale(1.02);
            box-shadow: 0 20px 40px var(--shadow-heavy);
        }
        
        .image-actions {
            margin-top: 1.5rem;
            display: flex;
            gap: 1rem;
            justify-content: center;
            flex-wrap: wrap;
        }
        
        .action-btn {
            padding: 0.8rem 1.5rem;
            border: 1px solid var(--medium-gray);
            background: var(--white);
            color: var(--text-secondary);
            border-radius: 8px;
            cursor: pointer;
            transition: all 0.2s ease;
            font-family: inherit;
            font-size: 0.9rem;
            display: flex;
            align-items: center;
            gap: 0.5rem;
        }
        
        .action-btn:hover {
            background: var(--light-gray);
            border-color: var(--dark-gray);
            color: var(--text-primary);
        }
        
        .side-panel {
            width: 320px;
            background: var(--white);
            border-left: 1px solid var(--medium-gray);
            padding: 2rem;
            overflow-y: auto;
            box-shadow: -4px 0 16px var(--shadow-light);
        }
        
        .side-panel h3 {
            color: var(--text-primary);
            margin-bottom: 1.5rem;
            font-size: 1.3rem;
            font-weight: 500;
            padding-bottom: 0.5rem;
            border-bottom: 2px solid var(--light-gray);
        }
        
        .history-item {
            background: var(--light-gray);
            border-radius: 12px;
            padding: 1rem;
            margin-bottom: 1rem;
            cursor: pointer;
            transition: all 0.2s ease;
            border: 1px solid transparent;
        }
        
        .history-item:hover {
            background: var(--medium-gray);
            border-color: var(--primary-blue);
        }
        
        .history-prompt {
            font-size: 0.9rem;
            color: var(--text-secondary);
            margin-bottom: 0.5rem;
            line-height: 1.4;
        }
        
        .history-image {
            width: 100%;
            height: 120px;
            object-fit: cover;
            border-radius: 8px;
            margin-bottom: 0.5rem;
        }
        
        .history-timestamp {
            font-size: 0.8rem;
            color: var(--text-secondary);
        }
        
        .toggle-panel-btn {
            position: fixed;
            top: 2rem;
            right: 2rem;
            background: var(--primary-blue);
            color: var(--white);
            border: none;
            padding: 0.8rem;
            border-radius: 50%;
            cursor: pointer;
            box-shadow: 0 4px 16px rgba(26, 115, 232, 0.3);
            transition: all 0.2s ease;
            z-index: 1000;
        }
        
        .toggle-panel-btn:hover {
            transform: scale(1.1);
            box-shadow: 0 6px 20px rgba(26, 115, 232, 0.4);
        }
        
        .panel-hidden .side-panel {
            transform: translateX(100%);
        }
        
        .panel-hidden .toggle-panel-btn {
            right: 2rem;
        }
        
        @media (max-width: 1200px) {
            .side-panel {
                position: fixed;
                top: 0;
                right: 0;
                height: 100vh;
                z-index: 999;
                transform: translateX(100%);
                transition: transform 0.3s cubic-bezier(0.4, 0, 0.2, 1);
            }
            
            .panel-visible .side-panel {
                transform: translateX(0);
            }
        }
        
        @media (max-width: 768px) {
            .header {
                padding: 1.5rem 2rem;
            }
            
            .header h1 {
                font-size: 2.2rem;
            }
            
            .content-area {
                padding: 2rem 1.5rem;
            }
            
            .input-section,
            .result-section {
                padding: 2rem 1.5rem;
            }
            
            .side-panel {
                width: 100%;
                max-width: 400px;
            }
            
            .toggle-panel-btn {
                top: 1rem;
                right: 1rem;
            }
        }
        
        .fade-in {
            animation: fadeIn 0.5s ease-in;
        }
        
        @keyframes fadeIn {
            from { opacity: 0; transform: translateY(20px); }
            to { opacity: 1; transform: translateY(0); }
        }
        
        .advanced-settings {
            margin-top: 1.5rem;
            padding-top: 1.5rem;
            border-top: 1px solid var(--medium-gray);
        }
        
        .settings-toggle {
            background: none;
            border: none;
            color: var(--primary-blue);
            cursor: pointer;
            font-size: 0.9rem;
            padding: 0.5rem;
            display: flex;
            align-items: center;
            gap: 0.5rem;
            margin-bottom: 1rem;
        }
        
        .settings-toggle:hover {
            text-decoration: underline;
        }
        
        .settings-content {
            display: none;
            gap: 1rem;
            flex-direction: column;
        }
        
        .settings-content.show {
            display: flex;
        }
        
        .form-row {
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 1rem;
        }
        
        .form-group {
            display: flex;
            flex-direction: column;
            gap: 0.5rem;
        }
        
        .form-group label {
            font-size: 0.9rem;
            color: var(--text-secondary);
            font-weight: 500;
        }
        
        input[type="number"],
        input[type="range"],
        textarea {
            width: 100%;
            padding: 0.8rem 1rem;
            border: 2px solid var(--medium-gray);
            border-radius: 8px;
            font-size: 0.95rem;
            outline: none;
            transition: all 0.3s ease;
            font-family: inherit;
        }
        
        input[type="range"] {
            padding: 0;
        }
        
        textarea {
            resize: vertical;
            min-height: 80px;
        }
        
        input[type="number"]:focus,
        textarea:focus {
            border-color: var(--primary-blue);
            box-shadow: 0 0 0 4px rgba(26, 115, 232, 0.1);
        }
        
        .range-value {
            display: inline-block;
            min-width: 40px;
            text-align: center;
            font-weight: 600;
            color: var(--primary-blue);
        }
        
        .prompt-suggestions {
            margin-top: 1rem;
            padding: 1rem;
            background: var(--light-gray);
            border-radius: 12px;
        }
        
        .prompt-suggestions h4 {
            font-size: 0.9rem;
            color: var(--text-secondary);
            margin-bottom: 0.75rem;
        }
        
        .suggestion-chips {
            display: flex;
            flex-wrap: wrap;
            gap: 0.5rem;
        }
        
        .suggestion-chip {
            padding: 0.5rem 1rem;
            background: var(--white);
            border: 1px solid var(--medium-gray);
            border-radius: 20px;
            font-size: 0.85rem;
            cursor: pointer;
            transition: all 0.2s ease;
        }
        
        .suggestion-chip:hover {
            background: var(--primary-blue);
            color: var(--white);
            border-color: var(--primary-blue);
        }
        
        .batch-grid {
            display: grid;
            grid-template-columns: repeat(auto-fill, minmax(200px, 1fr));
            gap: 1rem;
            margin-top: 1rem;
        }
        
        .batch-image {
            border-radius: 12px;
            box-shadow: 0 4px 12px var(--shadow-light);
            cursor: pointer;
            transition: transform 0.2s ease;
        }
        
        .batch-image:hover {
            transform: scale(1.05);
        }
        
        .metadata {
            margin-top: 1rem;
            padding: 1rem;
            background: var(--light-gray);
            border-radius: 8px;
            font-size: 0.85rem;
            text-align: left;
        }
        
        .metadata-item {
            margin-bottom: 0.5rem;
            color: var(--text-secondary);
        }
        
        .metadata-item strong {
            color: var(--text-primary);
        }
        
        .enhance-btn {
            background: var(--success);
            color: var(--white);
        }
        
        .enhance-btn:hover {
            background: #2d8f47;
        }
    </style>
</head>
<body>
    <div class="app-container" id="appContainer">
        <div class="main-content">
            <header class="header">
                <div class="header-content">
                    <h1>🎭 Text-to-Image Generator</h1>
                    <p>Generate images from text descriptions with Stable Diffusion.</p>
                </div>
            </header>
            
            <main class="content-area">
                <section class="input-section fade-in">
                    <h2>Describe the face you want to generate</h2>
                    <form method="post" id="generateForm">
                        <div class="input-group">
                            <div class="text-input-container">
                                <input type="text" name="prompt" id="promptInput" placeholder="e.g., 'A young woman with long brown hair, blue eyes, fair skin, wearing a red dress'" required>
                            </div>
                            
                            <div class="prompt-suggestions">
                                <h4>💡 Prompt Suggestions:</h4>
                                <div class="suggestion-chips" id="suggestionChips">
                                    {% for suggestion in prompt_suggestions %}
                                    <span class="suggestion-chip" onclick="useSuggestion('{{ suggestion }}')">{{ suggestion[:50] }}{% if suggestion|length > 50 %}...{% endif %}</span>
                                    {% endfor %}
                                </div>
                            </div>
                            
                            <div class="advanced-settings">
                                <button type="button" class="settings-toggle" onclick="toggleSettings()">
                                    <span id="settingsIcon">▼</span> Advanced Settings
                                </button>
                                <div class="settings-content" id="settingsContent">
                                    <div class="form-row">
                                        <div class="form-group">
                                            <label>Negative Prompt (what to avoid):</label>
                                            <textarea name="negative_prompt" placeholder="e.g., blurry, distorted, low quality, deformed"></textarea>
                                        </div>
                                    </div>
                                    <div class="form-row">
                                        <div class="form-group">
                                            <label>Inference Steps: <span class="range-value" id="stepsValue">20</span></label>
                                            <input type="range" name="num_steps" id="numSteps" min="10" max="50" value="20" oninput="document.getElementById('stepsValue').textContent = this.value">
                                        </div>
                                        <div class="form-group">
                                            <label>Guidance Scale: <span class="range-value" id="guidanceValue">7.0</span></label>
                                            <input type="range" name="guidance_scale" id="guidanceScale" min="1" max="20" step="0.5" value="7.0" oninput="document.getElementById('guidanceValue').textContent = this.value">
                                        </div>
                                    </div>
                                    <div class="form-row">
                                        <div class="form-group">
                                            <label>Seed (for reproducibility):</label>
                                            <input type="number" name="seed" id="seedInput" placeholder="Leave empty for random">
                                        </div>
                                        <div class="form-group">
                                            <label>Batch Count (number of images):</label>
                                            <input type="number" name="num_images" id="numImages" min="1" max="4" value="1">
                                        </div>
                                    </div>
                                    <div class="form-row">
                                        <div class="form-group">
                                            <label>Image Width:</label>
                                            <input type="number" name="width" id="widthInput" min="256" max="1024" step="64" value="512">
                                        </div>
                                        <div class="form-group">
                                            <label>Image Height:</label>
                                            <input type="number" name="height" id="heightInput" min="256" max="1024" step="64" value="512">
                                        </div>
                                    </div>
                                </div>
                            </div>
                            
                            <button type="submit" class="generate-btn" id="generateBtn">
                                <span>🎭 Generate Face</span>
                            </button>
                        </div>
                    </form>
                </section>
                
                <section class="loading-section" id="loadingSection">
                    <div class="loading-spinner"></div>
                    <p class="loading-text">Generating your image with Stable Diffusion...</p>
                    <div class="progress-bar">
                        <div class="progress-fill"></div>
                    </div>
                </section>
                
                {% if image_urls %}
                <section class="result-section fade-in">
                    <h3>🎭 Generated Face{% if image_urls|length > 1 %}s{% endif %}</h3>
                    {% if image_urls|length == 1 %}
                    <img src="{{ image_urls[0] }}" alt="Generated image" class="generated-image" id="generatedImage">
                    {% else %}
                    <div class="batch-grid">
                        {% for url in image_urls %}
                        <img src="{{ url }}" alt="Generated Face {{ loop.index }}" class="batch-image" onclick="selectImage('{{ url }}')">
                        {% endfor %}
                    </div>
                    {% endif %}
                    {% if metadata %}
                    <div class="metadata">
                        <div class="metadata-item"><strong>Prompt:</strong> {{ metadata.prompt }}</div>
                        {% if metadata.negative_prompt %}<div class="metadata-item"><strong>Negative Prompt:</strong> {{ metadata.negative_prompt }}</div>{% endif %}
                        <div class="metadata-item"><strong>Steps:</strong> {{ metadata.steps }} | <strong>Guidance:</strong> {{ metadata.guidance_scale }} | <strong>Seed:</strong> {{ metadata.seed }}</div>
                        <div class="metadata-item"><strong>Size:</strong> {{ metadata.width }}x{{ metadata.height }} | <strong>Generated:</strong> {{ metadata.timestamp }}</div>
                    </div>
                    {% endif %}
                    <div class="image-actions">
                        <button class="action-btn" onclick="downloadImage()">
                            📥 Download
                        </button>
                        <button class="action-btn" onclick="addToHistory()">
                            💾 Save to History
                        </button>
                        <button class="action-btn enhance-btn" onclick="enhanceImage()">
                            ✨ Enhance/Upscale
                        </button>
                        <button class="action-btn" onclick="shareImage()">
                            🔗 Share
                        </button>
                    </div>
                </section>
                {% elif image_url %}
                <section class="result-section fade-in">
                    <h3>🎭 Generated Face</h3>
                    <img src="{{ image_url }}" alt="Generated image" class="generated-image" id="generatedImage">
                    <div class="image-actions">
                        <button class="action-btn" onclick="downloadImage()">
                            📥 Download
                        </button>
                        <button class="action-btn" onclick="addToHistory()">
                            💾 Save to History
                        </button>
                        <button class="action-btn enhance-btn" onclick="enhanceImage()">
                            ✨ Enhance/Upscale
                        </button>
                        <button class="action-btn" onclick="shareImage()">
                            🔗 Share
                        </button>
                    </div>
                </section>
                {% endif %}
            </main>
        </div>
        
        <aside class="side-panel" id="sidePanel">
            <h3>📚 Generation History</h3>
            <div id="historyContainer">
                <p style="color: var(--text-secondary); text-align: center; font-style: italic;">
                    No previous generations yet. Start creating to build your collection!
                </p>
            </div>
        </aside>
    </div>
    
    <button class="toggle-panel-btn" id="togglePanelBtn" title="Toggle History Panel">
        📚
    </button>
    
    <script>
        // Panel toggle functionality
        const toggleBtn = document.getElementById('togglePanelBtn');
        const appContainer = document.getElementById('appContainer');
        const sidePanel = document.getElementById('sidePanel');
        
        toggleBtn.addEventListener('click', () => {
            appContainer.classList.toggle('panel-visible');
        });
        
        // Form submission handling
        const form = document.getElementById('generateForm');
        const loadingSection = document.getElementById('loadingSection');
        const generateBtn = document.getElementById('generateBtn');
        
        form.addEventListener('submit', function() {
            loadingSection.classList.add('show');
            generateBtn.disabled = true;
            generateBtn.innerHTML = '<span>🔄 Generating...</span>';
            
            // Simulate progress for better UX
            setTimeout(() => {
                if (loadingSection.classList.contains('show')) {
                    loadingSection.querySelector('.loading-text').textContent = 'Processing your description...';
                }
            }, 1000);
        });
        
        // Image actions
        function downloadImage() {
            const img = document.getElementById('generatedImage');
            if (img) {
                const link = document.createElement('a');
                link.download = 'generated-face.png';
                link.href = img.src;
                link.click();
            }
        }
        
        function addToHistory() {
            const img = document.getElementById('generatedImage');
            if (!img) {
                const batchImages = document.querySelectorAll('.batch-image');
                if (batchImages.length > 0) {
                    img = batchImages[0];
                }
            }
            const prompt = document.querySelector('input[name="prompt"]').value;
            if (img && prompt) {
                addHistoryItem(prompt, img.src);
            }
        }
        
        function shareImage() {
            if (navigator.share) {
                navigator.share({
                    title: 'Generated Face',
                    text: 'Check out this AI-generated face!',
                    url: window.location.href
                });
            } else {
                // Fallback: copy to clipboard
                navigator.clipboard.writeText(window.location.href);
                alert('Link copied to clipboard!');
            }
        }
        
        function addHistoryItem(prompt, imageSrc) {
            const historyContainer = document.getElementById('historyContainer');
            const historyItem = document.createElement('div');
            historyItem.className = 'history-item fade-in';
            
            const timestamp = new Date().toLocaleString();
            historyItem.innerHTML = `
                <div class="history-prompt">${prompt}</div>
                <img src="${imageSrc}" alt="Generated Face" class="history-image">
                <div class="history-timestamp">${timestamp}</div>
            `;
            
            // Add click to regenerate functionality
            historyItem.addEventListener('click', () => {
                document.querySelector('input[name="prompt"]').value = prompt;
                document.querySelector('.generate-btn').click();
            });
            
            historyContainer.insertBefore(historyItem, historyContainer.firstChild);
            
            // Remove placeholder text if it exists
            const placeholder = historyContainer.querySelector('p');
            if (placeholder) {
                placeholder.remove();
            }
        }
        
        // Auto-hide panel on mobile after selection
        if (window.innerWidth <= 1200) {
            document.addEventListener('click', (e) => {
                if (!sidePanel.contains(e.target) && !toggleBtn.contains(e.target)) {
                    appContainer.classList.remove('panel-visible');
                }
            });
        }
        
        // Advanced settings toggle
        function toggleSettings() {
            const content = document.getElementById('settingsContent');
            const icon = document.getElementById('settingsIcon');
            content.classList.toggle('show');
            icon.textContent = content.classList.contains('show') ? '▲' : '▼';
        }
        
        // Use suggestion
        function useSuggestion(suggestion) {
            document.getElementById('promptInput').value = suggestion;
        }
        
        // Select image from batch
        function selectImage(url) {
            const img = document.createElement('img');
            img.src = url;
            img.className = 'generated-image';
            img.id = 'generatedImage';
            img.alt = 'Generated image';
            const batchGrid = document.querySelector('.batch-grid');
            if (batchGrid) {
                batchGrid.parentNode.replaceChild(img, batchGrid);
            }
        }
        
        // Enhance/Upscale image
        function enhanceImage() {
            let img = document.getElementById('generatedImage');
            if (!img) {
                const batchImages = document.querySelectorAll('.batch-image');
                if (batchImages.length > 0) {
                    img = batchImages[0];
                }
            }
            if (img) {
                const originalSrc = img.src;
                img.style.opacity = '0.7';
                fetch('/enhance', {
                    method: 'POST',
                    headers: {'Content-Type': 'application/json'},
                    body: JSON.stringify({image_url: originalSrc})
                })
                .then(response => response.json())
                .then(data => {
                    if (data.enhanced_url) {
                        img.src = data.enhanced_url;
                        img.style.opacity = '1';
                        alert('Image enhanced and upscaled successfully!');
                    } else if (data.error) {
                        alert('Enhancement failed: ' + data.error);
                        img.style.opacity = '1';
                    }
                })
                .catch(err => {
                    alert('Enhancement failed: ' + err);
                    img.style.opacity = '1';
                });
            } else {
                alert('No image to enhance');
            }
        }
        
        // Load history on page load
        window.addEventListener('load', function() {
            fetch('/api/history')
                .then(response => response.json())
                .then(data => {
                    if (data.length > 0) {
                        const container = document.getElementById('historyContainer');
                        const placeholder = container.querySelector('p');
                        if (placeholder) placeholder.remove();
                        data.forEach(item => {
                            addHistoryItem(item.prompt, item.image_url, item.timestamp);
                        });
                    }
                });
        });
        
        // Update addHistoryItem to accept timestamp
        function addHistoryItem(prompt, imageSrc, timestamp) {
            const historyContainer = document.getElementById('historyContainer');
            const historyItem = document.createElement('div');
            historyItem.className = 'history-item fade-in';
            
            const ts = timestamp || new Date().toLocaleString();
            historyItem.innerHTML = `
                <div class="history-prompt">${prompt}</div>
                <img src="${imageSrc}" alt="Generated Face" class="history-image">
                <div class="history-timestamp">${ts}</div>
            `;
            
            historyItem.addEventListener('click', () => {
                document.querySelector('input[name="prompt"]').value = prompt;
                document.querySelector('.generate-btn').click();
            });
            
            historyContainer.insertBefore(historyItem, historyContainer.firstChild);
            
            const placeholder = historyContainer.querySelector('p');
            if (placeholder) {
                placeholder.remove();
            }
        }
    </script>
</body>
</html>
"""

@app.route("/", methods=["GET", "POST"])
def index():
    image_url = None
    image_urls = None
    metadata = None
    
    if request.method == "POST":
        try:
            prompt = request.form.get("prompt", "")
            negative_prompt = request.form.get("negative_prompt", "")
            num_steps = int(request.form.get("num_steps", 20))
            guidance_scale = float(request.form.get("guidance_scale", 7.0))
            seed = request.form.get("seed", "")
            num_images = int(request.form.get("num_images", 1))
            width = int(request.form.get("width", 512))
            height = int(request.form.get("height", 512))
            
            # Validate dimensions
            width = max(256, min(1024, width))
            height = max(256, min(1024, height))
            num_images = max(1, min(4, num_images))
            
            # Set seed if provided
            generator = None
            if seed and seed.strip():
                try:
                    generator = torch.Generator(device=device).manual_seed(int(seed))
                except:
                    generator = None
            
            # Generate images
            images = []
            for i in range(num_images):
                if generator:
                    # Use different seed for each image in batch
                    gen = torch.Generator(device=device).manual_seed(int(seed) + i if seed else None)
                else:
                    gen = generator
                
                kwargs = {
                    "prompt": prompt,
                    "num_inference_steps": num_steps,
                    "guidance_scale": guidance_scale,
                    "width": width,
                    "height": height
                }
                
                if negative_prompt:
                    kwargs["negative_prompt"] = negative_prompt
                if gen:
                    kwargs["generator"] = gen
                
                result = pipe(**kwargs)
                images.append(result.images[0])
            
            # Save images
            os.makedirs("static", exist_ok=True)
            saved_urls = []
            for img in images:
                filename = f"static/{uuid.uuid4()}.png"
                img.save(filename)
                saved_urls.append("/" + filename)
            
            # Create metadata
            metadata = {
                "prompt": prompt,
                "negative_prompt": negative_prompt if negative_prompt else None,
                "steps": num_steps,
                "guidance_scale": guidance_scale,
                "seed": seed if seed else "random",
                "width": width,
                "height": height,
                "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            }
            
            # Save to history
            history = load_history()
            history_item = {
                "id": str(uuid.uuid4()),
                "prompt": prompt,
                "image_url": saved_urls[0],
                "timestamp": metadata["timestamp"],
                "metadata": metadata
            }
            history.insert(0, history_item)
            # Keep only last 50 items
            history = history[:50]
            save_history(history)
            
            if len(saved_urls) == 1:
                image_url = saved_urls[0]
            else:
                image_urls = saved_urls

        except Exception as e:
            return f"<h3>Error generating image:</h3><p>{str(e)}</p>"

    return render_template_string(
        HTML_PAGE, 
        image_url=image_url,
        image_urls=image_urls,
        metadata=metadata,
        prompt_suggestions=PROMPT_SUGGESTIONS
    )

@app.route("/api/history", methods=["GET"])
def get_history():
    history = load_history()
    return jsonify(history[:20])  # Return last 20 items

@app.route("/enhance", methods=["POST"])
def enhance_image():
    try:
        data = request.get_json()
        image_url = data.get("image_url", "")
        
        if not image_url:
            return jsonify({"error": "No image URL provided"}), 400
        
        # Load image
        if image_url.startswith("/"):
            image_path = image_url[1:]  # Remove leading slash
        else:
            image_path = image_url
        
        if not os.path.exists(image_path):
            return jsonify({"error": "Image not found"}), 404
        
        # Enhance image
        img = Image.open(image_path)
        
        # Upscale by 2x using LANCZOS resampling
        new_size = (img.width * 2, img.height * 2)
        enhanced = img.resize(new_size, Image.Resampling.LANCZOS)
        
        # Apply slight sharpening
        enhanced = enhanced.filter(ImageFilter.SHARPEN)
        
        # Enhance contrast slightly
        enhancer = ImageEnhance.Contrast(enhanced)
        enhanced = enhancer.enhance(1.1)
        
        # Save enhanced image
        filename = f"static/{uuid.uuid4()}.png"
        enhanced.save(filename)
        enhanced_url = "/" + filename
        
        return jsonify({"enhanced_url": enhanced_url})
        
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == "__main__":
    os.makedirs("static", exist_ok=True)
    port = int(os.getenv("PORT", 5000))
    debug = os.getenv("FLASK_ENV") == "development"
    host = os.getenv("HOST", "0.0.0.0")
    print("Starting Flask server...")
    print(f"Open your browser and go to http://{host}:{port}")
    app.run(host=host, port=port, debug=debug)