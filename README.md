# Text2Cad 
# Multi Agent 

This project uses a team of AI agents to turn text prompts into 3D CAD models.

## How to Run

1.  **Set Up API Keys:**
    * Get an API key from OpenRouter and set it as an environment variable named `OPENAI_API_KEY`.

2.  **Create Environment:**
    ```bash
    python -m venv .venv
    .venv\Scripts\activate
    ```

3.  **Install Dependencies:**
    ```bash
    pip install -r requirements.txt
    ```

4. **Local Vector DB Setup (one-time)**
    
    * make chroma_db folder inside repository

    * for code data : from hugging face -- hf://datasets/ThomasTheMaker/TextToCadQuery-2/data_train.jsonl

    * for planning data use raw_data.csv

    ```bash
    python ingest_code_data.py    
    python ingest_planning_data.py
    ```

5.  **Run the Program:**
    ```bash
    python main.py "a simple 50mm cube"
    ```

