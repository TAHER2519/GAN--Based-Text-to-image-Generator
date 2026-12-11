# Text-to-Image Generator

A Flask web application that generates images from text prompts with the
Stable Diffusion v1.5 model. It includes adjustable generation settings,
negative prompts, batch generation, image enhancement, and a generation
history.

> **Hardware:** Image generation is computationally intensive. A CUDA-capable
> GPU is recommended; CPU generation can be very slow. The first run downloads
> the model weights and may require several gigabytes of disk space.

## Requirements

- Python 3.10 or later
- A Hugging Face account and access to the model repository
- A CUDA-capable GPU for practical generation speed (optional)

## Run locally

1. Clone the repository and enter its directory:

   ```bash
   git clone https://github.com/TAHER2519/GAN--Based-Text-to-image-Generator.git
   cd GAN--Based-Text-to-image-Generator
   ```

2. Create and activate a virtual environment:

   ```bash
   python -m venv .venv
   ```

   Windows PowerShell:

   ```powershell
   .\.venv\Scripts\Activate.ps1
   ```

   macOS/Linux:

   ```bash
   source .venv/bin/activate
   ```

3. Install dependencies:

   ```bash
   python -m pip install --upgrade pip
   pip install -r requirements.txt
   ```

   For GPU acceleration, install the PyTorch build that matches your CUDA
   version using the [official PyTorch instructions](https://pytorch.org/get-started/locally/).

4. If Hugging Face requires authentication to download the model, create a
   read token and set `HF_TOKEN`. You can copy `.env.example` to `.env` for
   reference, but the application reads environment variables and does not
   automatically load `.env`.

   Windows PowerShell:

   ```powershell
   $env:HF_TOKEN = "hf_your_token"
   ```

   macOS/Linux:

   ```bash
   export HF_TOKEN="hf_your_token"
   ```

5. Start the application:

   ```bash
   python app.py
   ```

6. Open [http://localhost:5000](http://localhost:5000).

The application also reads `HOST` (default `0.0.0.0`), `PORT` (default
`5000`), and `FLASK_ENV` (set to `development` to enable Flask debug mode)
from the environment.

## Docker

Docker and Docker Compose instructions are in [DEPLOYMENT.md](DEPLOYMENT.md).
Set `HF_TOKEN` in your environment or a local `.env` file before starting
Compose; never commit the `.env` file.

## Project files

- `app.py` — Flask application and Stable Diffusion integration
- `requirements.txt` — Python dependencies
- `Dockerfile`, `docker-compose.yml` — container configuration
- `DEPLOYMENT.md` — deployment notes
- `GITHUB_SETUP.md` — steps to review and push changes to GitHub

Generated images and generation history are local runtime data and are
excluded from future Git additions. In Docker Compose, generated images are
stored in the mounted `static/` directory; generation history remains inside
the container.

## Model and licensing

The application downloads `runwayml/stable-diffusion-v1-5` from Hugging Face.
Review the model's access requirements and license before using or distributing
generated content. This repository does not currently include a software
license; add a `LICENSE` file before granting others reuse rights.
