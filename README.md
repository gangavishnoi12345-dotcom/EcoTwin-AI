# EcoTwin AI — Sustainable City Simulator

A beginner-friendly C++17 project for first-year B.Tech AI & ML. Enter a city’s population, budget and pollution score to produce an illustrative sustainability plan. An optional local generative AI model expands the plan with suggestions and trade-offs.

## Colour dashboard

Open `dashboard.html` in a browser for the interactive demo. It includes city inputs, a budget chart, project cards and a downloadable report. The browser calculates the illustrative plan locally using the same rules as the C++ simulator.

To enable the AI advisor, build the C++ executable using the CMake steps below, start Ollama with a local model, then run from this project folder:

```sh
python server.py
```

Open http://127.0.0.1:8765 in your browser. The advisor runs the C++ simulator and sends its prompt to local Ollama. The default model is `llama3.2`. Set the `ECOTWIN_MODEL` environment variable before starting the server to use another installed local model. The server is intended for local demos.

## Features

- Validates city inputs and prioritizes sample projects according to pollution.
- Selects actions within the supplied budget and displays estimated spending.
- Saves the plan and a prompt for optional AI generation.
- Uses a local Ollama model to generate additional recommendations.

## Run the C++ simulator

Install a C++17 compiler. From the project folder, use one of these options.

### With g++

```sh
g++ -std=c++17 main.cpp -o ecotwin
```

Run `./ecotwin` on Linux/macOS or `./ecotwin.exe` on Windows PowerShell.

### With CMake

```sh
cmake -S . -B build
cmake --build build
```

Run `./build/ecotwin` on Linux/macOS. With a Windows Visual Studio generator, run `./build/Debug/ecotwin.exe` from the project folder. Other Windows generators may place the executable directly in `build`.

## Optional generative AI

1. Install [Ollama](https://ollama.com/) and Python 3.
2. Start Ollama and install a local model, for example `ollama pull llama3.2`.
3. Run the C++ simulator once from the project folder.
4. Run `python ai_generate.py` from the same folder. To select another installed local model, use `python ai_generate.py --model MODEL_NAME`.

The helper sends `city_prompt.txt` to the local Ollama server at `localhost:11434` and saves the generated text to `ai_plan.txt`. Model downloads require internet access and disk space. See the [Ollama generate API](https://docs.ollama.com/api/generate).

The C++ simulator works without Python or an AI model. Its initial plan uses fixed rules; the optional model generates the AI recommendations.

## Example inputs

| Field | Value |
| --- | --- |
| City | Greenfield |
| Population | 10000 |
| Budget (lakh INR) | 100 |
| Pollution score (0–100) | 80 |

Try changing the budget or pollution score to see how the selected actions change.

## Project structure

```text
EcoTwin-AI/
  dashboard.html      Interactive browser dashboard
  server.py           Local C++ and Ollama bridge for AI suggestions
  main.cpp       C++ simulator
  ai_generate.py     Local AI integration
  CMakeLists.txt     Build configuration
  README.md          Setup and project overview
  .gitignore         Generated files excluded from Git
```

## Sustainable Development Goals

- SDG 7 — Affordable and Clean Energy
- SDG 11 — Sustainable Cities and Communities
- SDG 13 — Climate Action

## Limitations

Costs are fictional, scaled by population for demonstration. The pollution score is a user-provided index without a scientific calibration. The program does not predict real environmental outcomes. AI responses can contain errors and should be reviewed before use in real planning.

## Upload to GitHub

Create an empty GitHub repository, then run these commands in the project folder. Replace `YOUR_REPOSITORY_URL` with its HTTPS URL.

```sh
git init
git add .
git commit -m "Add EcoTwin AI sustainable city simulator"
git branch -M main
git remote add origin YOUR_REPOSITORY_URL
git push -u origin main
```
