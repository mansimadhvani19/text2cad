import pandas as pd
import chromadb
import os
from chromadb.utils import embedding_functions

# CONFIGURATION
INPUT_CSV = "raw_data.csv"
DB_PATH = "./repository/chroma_db"
COLLECTION_NAME = "design_patterns"
BATCH_SIZE = 500  # Process 500 rows at a time to save RAM

def ingest_planning_data():
    print(f"🚀 Starting Ingestion of {INPUT_CSV}...")
    
    # 1. Initialize ChromaDB
    client = chromadb.PersistentClient(path=DB_PATH)
    emb_fn = embedding_functions.DefaultEmbeddingFunction()
    
    # Delete existing collection if we are restarting, then create new
    try:
        client.delete_collection(COLLECTION_NAME)
    except:
        pass
    collection = client.create_collection(name=COLLECTION_NAME, embedding_function=emb_fn)
    
    # 2. Read Large CSV in Chunks
    # We iterate through the file to avoid loading all 214k rows into memory
    chunk_iterator = pd.read_csv(INPUT_CSV, chunksize=BATCH_SIZE, encoding='utf-8-sig', low_memory=False)
    
    total_processed = 0
    
    for chunk in chunk_iterator:
        # Prepare Batch Data
        documents = []
        metadatas = []
        ids = []
        
        chunk['uid'] = chunk['uid'].ffill() # Fix merged cells
        
        # Group by UID within this chunk (Note: simplified for speed, might split some large merged rows)
        # For a truly robust ingest of merged rows, we'd need to preprocess the CSV first.
        # Assuming 1 row = 1 valid entry for now based on 'abstract' or 'expert' availability.
        
        for index, row in chunk.iterrows():
            # Only ingest if we have Expert Logic
            if pd.notna(row.get('expert')):
                
                # The "Document" is what we search against (Abstract + Prompt)
                search_text = f"{row.get('prompt', '')} {row.get('abstract', '')}"
                
                documents.append(str(row['expert'])) # The logic we return
                
                metadatas.append({
                    "user_request": str(row.get('prompt', '')),
                    "tags": str(row.get('keywords', ''))
                })
                ids.append(f"plan_{row['uid']}_{index}")
        
        # Add to Chroma
        if documents:
            collection.add(documents=documents, metadatas=metadatas, ids=ids)
            total_processed += len(documents)
            print(f"   Processed {total_processed} patterns...", end='\r')

    print(f"\n✅ DONE! Ingested {total_processed} planning patterns into ChromaDB.")

if __name__ == "__main__":
    if os.path.exists(INPUT_CSV):
        ingest_planning_data()
    else:
        print(f"❌ File {INPUT_CSV} not found.")