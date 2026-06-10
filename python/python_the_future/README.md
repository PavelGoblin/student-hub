# Python the Future

An interactive Python learning platform designed for Bengali-speaking students. Features a comprehensive textbook with live code execution capabilities.

## Live Demo

📚 **Part of [Student Hub](https://github.com/PavelGoblin/student-hub)** | [▶ Live Preview](https://html-preview.github.io/?url=https://github.com/PavelGoblin/student-hub/blob/main/python/python_the_future/index.html)

**[Click here to use the IDE](https://pavelgoblin.github.io/python_the_future/)**

## Features

- **Interactive Code Editor**: Write and execute Python code directly in your browser
- **Bengali Textbook**: Complete Python textbook in Bengali covering fundamentals to advanced topics
- **Live Execution Server**: Backend server (`ide_server.py`) that safely executes Python code with timeout handling
- **Safe Sandbox**: Code execution is restricted with a custom builtins sandbox and 15-second timeout

## Getting Started

### Prerequisites
- Python 3.x

### Running Locally

1. Clone the repository:
   ```bash
   git clone https://github.com/PavelGoblin/python_the_future.git
   cd python_the_future
   ```

2. Start the server:
   ```bash
   python ide_server.py
   ```

3. Open your browser and navigate to `http://localhost:5000`

The server serves the textbook HTML and provides a `/run` endpoint for executing Python code.

## Project Structure

```
├── ide_server.py            # Backend server (HTTP + code executor)
├── index.html               # Bengali Python textbook with embedded IDE
└── README.md                # This file
```

## Tech Stack

- **Backend**: Python `http.server` with `ThreadPoolExecutor` for parallel code execution
- **Frontend**: Single-page HTML application with embedded JavaScript code editor
- **Execution**: Safe sandboxed Python execution with restricted globals and timeout

## License

MIT
