import os
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import FAISS
from langchain_community.vectorstores.utils import DistanceStrategy
from langchain_community.embeddings import HuggingFaceEmbeddings
from tqdm import tqdm

# Paths for indexing and documents
cpath = os.path.dirname(os.path.abspath(__file__))
index_folder = os.path.join(cpath, "rag", "index")
index_path = os.path.join(index_folder, "faiss_index")
unprocessed_directory = os.path.join(cpath, "rag", "data", "unprocessed_docs")
index_directory = os.path.join(cpath, "rag", "data", "index")

# Initialize embeddings - adjust model_name and device as needed
embeddings = HuggingFaceEmbeddings(
    model_name="all-MiniLM-L6-v2",
    model_kwargs={"device": "cpu"},
)

def index_faiss(file_list):
    # Load documents from PDF files
    loaders = [PyPDFLoader(f) for f in file_list]
    pages = []
    for loader in loaders:
        pages.extend(loader.load())

    # Split documents into chunks
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=600,
        chunk_overlap=42,
        strip_whitespace=True,
    )
    docs = text_splitter.split_documents(pages)

    print("FAISS index path:", index_path)

    # Load or create FAISS index and add documents
    if os.path.exists(index_path):
        faiss_db = FAISS.load_local(index_path, embeddings, allow_dangerous_deserialization=True)
        for doc in tqdm(docs, desc="Indexing documents"):
            faiss_db.add_documents([doc])
        faiss_db.save_local(index_path)
    else:
        os.makedirs(index_folder, exist_ok=True)
        faiss_db = FAISS.from_documents(docs, embeddings, distance_strategy=DistanceStrategy.COSINE)
        faiss_db.save_local(index_path)

    print("FAISS indexing completed.")

def initiate_indexing():
    # List all PDF files for indexing
    file_list = [
        os.path.join(unprocessed_directory, file)
        for file in os.listdir(unprocessed_directory)
        if file.endswith(".pdf")
    ]

    if not file_list:
        print("No PDF files found for indexing.")
        return

    index_faiss(file_list)

    # Optionally remove processed files after indexing
    for f in file_list:
        os.remove(f)

def search_faiss(query):
    response = {"page_content": "", "page": 0, "source": "", "distance": 100}
    file_data = "No files Found"
    page_data = ""

    if os.path.exists(index_path):
        faiss_db = FAISS.load_local(index_path, embeddings, allow_dangerous_deserialization=True)
        results = faiss_db.similarity_search_with_score(query, k=1)
        print("Search results with scores:", results)

        for doc, score in results:
            score_percent = round(score * 100)
            if score_percent < 60:
                response["page_content"] = doc.page_content
                response["page"] = doc.metadata.get("page", 0) + 1
                response["source"] = doc.metadata.get("source", "").split("\\")[-1]
                response["distance"] = score_percent

                docpath = "static/references"
                doclink = (
                    f"<a href='{docpath}/{response['source']}#Page={response['page']}' "
                    f"style='color:blue; z-index:10;' target='_blank'>{response['source']}</a>"
                )
                file_data = f'<span style="color: red;">{doclink} - pg: {response["page"]}:</span><br>'
                
                file_data_2 = {
                    "Path": f"{docpath}/{response['source']}",
                    "source": response["source"],
                    "Page_no": str(response["page"]),
                }
                page_data = response["page_content"]
                break
        else:
            file_data = "No relevant files found"
            file_data_2 = None
            page_data = ""

    print("file data---->", file_data)
    print("page data---->", page_data)
    print("response---->", response)
    return file_data, page_data, file_data_2

if __name__ == "__main__":
    initiate_indexing()
    # Example query; uncomment to test
    # search_faiss("check of cooling cabinet")
