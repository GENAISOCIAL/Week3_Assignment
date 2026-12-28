# TN Schemes GraphRAG Chatbot

Question-answering over 53 Tamil Nadu government schemes using GraphRAG.

## Architecture
- Data: TN schemes scraped into schemes.csv
- Knowledge Graph: triples.csv (Department -OFFERS-> Scheme -BENEFITS-> Beneficiary, -PROVIDES-> Benefit, -SPONSORED_BY-> Sponsor)
- Vector Store: ChromaDB with sentence-transformers/all-MiniLM-L6-v2 embeddings
- Retrieval: similarity search (k=3) + graph relations for retrieved schemes
- LLM: Groq openai/gpt-oss-120b, answers grounded only in retrieved context

## Run
pip install -r requirements.txt
set GROQ_API_KEY=your_key
python ingest.py
python chatbot.py

## Example
Q: What subsidy do farmers get for gypsum and plant protection equipment?
A: Gypsum: 50% of material cost plus transport, capped at Rs.750/ha.
   Equipment: 50% of cost or Rs.800, whichever is lower.