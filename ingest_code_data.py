import pandas as pd
import chromadb
import os
from chromadb.utils import embedding_functions

# --- CONFIGURATION ---
# We use OPTION 2 (The Training Set - The biggest one)
DATASET_URL = "hf://datasets/ThomasTheMaker/TextToCadQuery-2/data_train.jsonl"

DB_PATH = "./repository/chroma_db"
COLLECTION_NAME = "code_examples"
MAX_ROWS = 10000  # Load 10,000 examples (You can increase this if you have time)

def ingest_code_data():
    print(f"Connecting to Hugging Face Dataset: TextToCadQuery-2 (Train)...")
    
    # 1. Load Data using Pandas
    # We use lines=True because it is a JSONL file
    try:
        df = pd.read_json(DATASET_URL, lines=True)
        
        # Slice the data if it's too big for your RAM
        if len(df) > MAX_ROWS:
            print(f"    Dataset has {len(df)} rows. Keeping top {MAX_ROWS} for speed.")
            df = df.head(MAX_ROWS)
            
        print(f"✅ Loaded {len(df)} rows successfully.")
    except Exception as e:
        print(f"❌ Error loading dataset: {e}")
        print("Try running: pip install huggingface_hub")
        print("If that fails, run: huggingface-cli login")
        return

    # 2. Initialize ChromaDB
    print("⚙️  Initializing ChromaDB...")
    client = chromadb.PersistentClient(path=DB_PATH)
    emb_fn = embedding_functions.DefaultEmbeddingFunction()
    
    # Reset collection to start fresh
    try:
        client.delete_collection(COLLECTION_NAME)
    except:
        pass
    collection = client.create_collection(name=COLLECTION_NAME, embedding_function=emb_fn)
    
    # 3. Process and Ingest
    print("📥 Ingesting into Vector Database...")
    
    documents = []
    metadatas = []
    ids = []
    
    # Iterate through the DataFrame
    for index, row in df.iterrows():
        # In this specific dataset, the text description is usually in 'description' or 'text'
        # and the code is in 'code' or 'output'. We try to find the right columns.
        
        # Try to find the description
        description = row.get('description')
        if not description:
            description = row.get('prompt')
        if not description:
            description = row.get('text', 'No description')

        # Try to find the code
        code = row.get('code')
        if not code:
            code = row.get('output')
            
        # If we have both, save them
        if description and code:
            documents.append(code) # The Code is the result we want to retrieve
            
            # Metadata helps us filter or debug
            metadatas.append({
                "description": str(description)[:300], # Keep metadata short
                "source": "TextToCadQuery-2"
            })
            ids.append(f"code_v2_{index}")
        
        # Batch insert every 200 items to keep it smooth
        if len(documents) >= 200:
            collection.add(documents=documents, metadatas=metadatas, ids=ids)
            documents = []
            metadatas = []
            ids = []
            print(f"    Processed {index + 1} examples...", end='\r')

    # Add any remaining items
    if documents:
        collection.add(documents=documents, metadatas=metadatas, ids=ids)

    print(f"\n✅ DONE! Ingested {len(df)} code patterns into ChromaDB.")

if __name__ == "__main__":
    ingest_code_data()