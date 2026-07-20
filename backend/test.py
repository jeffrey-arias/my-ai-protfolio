# test_parser.py
from services.parser import parse_all_knowledge

chunks = parse_all_knowledge("../knowledge")

for chunk in chunks[:3]:  # print first 3 chunks
    print(f"\n--- {chunk['id']} ---")
    print(chunk["text"][:200])
