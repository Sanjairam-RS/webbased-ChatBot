from pathlib import Path
from langchain_core.documents.base import Blob 
from langchain_community.document_loaders.parsers.pdf import PyMuPDFParser

current_dir = Path(__file__).parent
target_file = current_dir / 'agenticsystem.pdf'

# 1. Load the file path into a Blob
blob = Blob.from_path(target_file)

# 2. Use "page" mode to split the 150 pages structurally
parser = PyMuPDFParser(mode="page")

# 3. Use lazy_parse to stream pages one-by-one (saves server memory)
content_stream = parser.lazy_parse(blob)

# 4. Convert the stream to a list to count and verify the pages
all_pages = list(content_stream)

# 5. Print a clean, clear verification message
# print(f"✅ Success! Total pages extracted: {len(all_pages)}")

# # 6. Safely inspect specific pages instead of printing all 150 pages at once
# print("\n--- SAMPLE: FIRST 300 CHARACTERS OF PAGE 1 ---")
# print(all_pages[0].page_content[:300])
 