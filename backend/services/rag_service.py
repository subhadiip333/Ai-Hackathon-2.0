import os
from typing import List
from langchain_chroma import Chroma
from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter
from backend.services.llm_service import get_embeddings, get_llm
from backend.prompts.system_prompts import RAG_SYSTEM_PROMPT
from langchain_core.prompts import PromptTemplate
from langchain.chains import create_retrieval_chain
from langchain.chains.combine_documents import create_stuff_documents_chain

CHROMA_PERSIST_DIR = "d:/project/backend/vectorstore/chroma_db"

def get_vectorstore(user_id: str):
    embeddings = get_embeddings()
    # We namespace by user_id to keep data separate
    persist_directory = os.path.join(CHROMA_PERSIST_DIR, str(user_id))
    os.makedirs(persist_directory, exist_ok=True)
    return Chroma(persist_directory=persist_directory, embedding_function=embeddings)

def add_documents_to_rag(text: str, source: str, user_id: str) -> bool:
    try:
        # 1. Token optimization: Smart chunking
        text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=1000,
            chunk_overlap=200,
            length_function=len,
            is_separator_regex=False,
        )
        
        chunks = text_splitter.split_text(text)
        
        # 2. Add metadata
        documents = [Document(page_content=chunk, metadata={"source": source}) for chunk in chunks]
        
        # 3. Embed and store
        vectorstore = get_vectorstore(user_id)
        vectorstore.add_documents(documents)
        return True
    except Exception as e:
        print(f"Error adding to RAG: {e}")
        return False

def query_rag(question: str, user_id: str) -> str:
    try:
        vectorstore = get_vectorstore(user_id)
        retriever = vectorstore.as_retriever(search_kwargs={"k": 5}) # Get top 5 relevant chunks
        
        llm = get_llm()
        
        prompt = PromptTemplate(
            template=RAG_SYSTEM_PROMPT,
            input_variables=["context", "question"]
        )
        
        document_chain = create_stuff_documents_chain(llm, prompt)
        retrieval_chain = create_retrieval_chain(retriever, document_chain)
        
        response = retrieval_chain.invoke({"input": question})
        return response["answer"]
    except Exception as e:
        return f"Error querying RAG: {str(e)}"
