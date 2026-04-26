import os
from chunking import load_and_chunk_dataset
from chroma_store import store_documents

def main():
    print("Starting data ingestion process...")
    csv_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "dataset", "colleges.csv")
    
    if not os.path.exists(csv_path):
        print(f"Error: Dataset not found at {csv_path}")
        return
        
    documents = load_and_chunk_dataset(csv_path)
    store_documents(documents)
    print("Data ingestion complete!")

if __name__ == "__main__":
    main()
