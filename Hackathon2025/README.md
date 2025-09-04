# Getting Started

Follow these steps to set up and run the project:

## Prerequisites
- Python 3.12 or higher
- Git (optional, for cloning the repository)

## Setup Instructions

### 1. Create and activate the Virtual Environment
First, create and activate the Python virtual environment:
```bash
python -m venv agent
agent\Scripts\activate
```

### 2. Install Dependencies
Install all required packages using pip:
```bash
pip install -r .\requirements.txt
```

## Next Steps
After completing the setup, you should be ready to run the project. The main files in this project include:
- `agent.py` - Main agent functionality
- `chat.py` - Chat interface
- `chainlit.md` - Chainlit configuration

---

## Quick Start Commands
```bash
# To activate environment
agent\Scripts\activate
# To install dependencies 
pip install -r .\requirements.txt
# Run the API
python .\agent.py
# Run the UI
chainlit run .\chat.py
```