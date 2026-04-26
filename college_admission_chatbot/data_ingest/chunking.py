import pandas as pd
from typing import List
from langchain_core.documents import Document

def load_and_chunk_dataset(csv_path: str) -> List[Document]:
    """
    Loads the college dataset and creates LangChain Document objects.
    Each row is treated as a single chunk because college attributes are strongly
    coupled. We format the row into a readable text chunk so the embedding model
    can understand the semantic relationship between the fields.
    """
    df = pd.read_csv(csv_path)
    # Fill NaN values with empty string or 'Unknown'
    df = df.fillna('Unknown')
    
    documents = []
    for _, row in df.iterrows():
        # Create a rich text representation of the college data
        # This is CRITICAL for RAG performance so embeddings capture meaning.
        page_content = (
            f"College Name: {row.get('College Name', 'Unknown')}. "
            f"Location: {row.get('City', 'Unknown')}, {row.get('State', 'Unknown')}. "
            f"Stream: {row.get('Stream', 'Unknown')} in {row.get('Department', 'Unknown')}. "
            f"Entrance Exam Required: {row.get('Entrance Exam', 'Unknown')}. "
            f"12th Percentage Required: {row.get('12th Percentage Required', 'Unknown')}. "
            f"Hostel Facilities: {row.get('Hostel Facilities', 'Unknown')}. "
            f"Documents Required: {row.get('Required Documents', 'Unknown')}. "
            f"Application Dates: from {row.get('Application Start Date', 'Unknown')} to {row.get('Application End Date', 'Unknown')}. "
            f"Reservation Category: {row.get('Reservation', 'Unknown')}. "
            f"Rank Range (Cutoff): {row.get('Rank Range', 'Unknown')}. "
            f"Placement Companies: {row.get('Placement Companies', 'Unknown')}."
        )
        
        # Keep metadata for structured filtering if needed by Checklist agent
        metadata = {
            "college_name": str(row.get('College Name', '')),
            "state": str(row.get('State', '')),
            "stream": str(row.get('Stream', '')),
            "department": str(row.get('Department', '')),
            "minimum_percentage": str(row.get('12th Percentage Required', '')),
            "reservation": str(row.get('Reservation', ''))
        }
        
        doc = Document(page_content=page_content, metadata=metadata)
        documents.append(doc)
        
    print(f"Created {len(documents)} document chunks from {csv_path}")
    return documents
