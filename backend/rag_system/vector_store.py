"""
Vector store manager using ChromaDB for document embeddings
"""

import os
import logging
from typing import List, Optional
from langchain.schema import Document
from langchain_community.vectorstores import Chroma
from langchain_huggingface import HuggingFaceEmbeddings

logger = logging.getLogger(__name__)


class VectorStoreManager:
    """Manages ChromaDB vector store for document embeddings"""
    
    def __init__(self, persist_directory: str = "./chroma_db"):
        """
        Initialize vector store manager
        
        Args:
            persist_directory: Directory to persist ChromaDB data
        """
        self.persist_directory = persist_directory
        
        # Use free sentence-transformers for embeddings
        logger.info("Initializing HuggingFace embeddings (all-MiniLM-L6-v2)...")
        self.embeddings = HuggingFaceEmbeddings(
            model_name="sentence-transformers/all-MiniLM-L6-v2",
            model_kwargs={'device': 'cpu'},
            encode_kwargs={'normalize_embeddings': True}
        )
        
        # Initialize or load existing vector store
        self.vector_store = self._initialize_vector_store()
        logger.info("VectorStoreManager initialized successfully")
    
    def _initialize_vector_store(self) -> Chroma:
        """
        Initialize or load existing ChromaDB vector store
        
        Returns:
            Chroma vector store instance
        """
        try:
            # Check if vector store already exists
            if os.path.exists(self.persist_directory) and os.listdir(self.persist_directory):
                logger.info(f"Loading existing vector store from {self.persist_directory}")
                vector_store = Chroma(
                    persist_directory=self.persist_directory,
                    embedding_function=self.embeddings
                )
            else:
                logger.info(f"Creating new vector store at {self.persist_directory}")
                # Create empty vector store
                vector_store = Chroma(
                    persist_directory=self.persist_directory,
                    embedding_function=self.embeddings
                )
            
            return vector_store
            
        except Exception as e:
            logger.error(f"Error initializing vector store: {e}")
            raise RuntimeError(f"Failed to initialize vector store: {str(e)}")
    
    def add_documents(self, documents: List[Document]) -> List[str]:
        """
        Add documents to vector store
        
        Args:
            documents: List of LangChain Document objects
            
        Returns:
            List of document IDs
        """
        try:
            logger.info(f"Adding {len(documents)} documents to vector store...")
            
            # Add documents to vector store
            ids = self.vector_store.add_documents(documents)
            
            logger.info(f"Successfully added {len(ids)} documents to vector store")
            return ids
            
        except Exception as e:
            logger.error(f"Error adding documents to vector store: {e}")
            raise RuntimeError(f"Failed to add documents: {str(e)}")
    
    def similarity_search(
        self, 
        query: str, 
        k: int = 3,
        filter: Optional[dict] = None
    ) -> List[Document]:
        """
        Search for similar documents
        
        Args:
            query: Search query
            k: Number of results to return
            filter: Optional metadata filter
            
        Returns:
            List of similar documents
        """
        try:
            logger.info(f"Searching for: '{query}' (top {k} results)")
            
            # Perform similarity search
            results = self.vector_store.similarity_search(
                query=query,
                k=k,
                filter=filter
            )
            
            logger.info(f"Found {len(results)} relevant documents")
            return results
            
        except Exception as e:
            logger.error(f"Error during similarity search: {e}")
            return []
    
    def similarity_search_with_score(
        self, 
        query: str, 
        k: int = 3
    ) -> List[tuple]:
        """
        Search for similar documents with relevance scores
        
        Args:
            query: Search query
            k: Number of results to return
            
        Returns:
            List of tuples (Document, score)
        """
        try:
            logger.info(f"Searching with scores for: '{query}' (top {k} results)")
            
            # Perform similarity search with scores
            results = self.vector_store.similarity_search_with_score(
                query=query,
                k=k
            )
            
            logger.info(f"Found {len(results)} relevant documents with scores")
            return results
            
        except Exception as e:
            logger.error(f"Error during similarity search with scores: {e}")
            return []
    
    def delete_collection(self):
        """Delete the entire vector store collection"""
        try:
            logger.warning("Deleting vector store collection...")
            self.vector_store.delete_collection()
            logger.info("Vector store collection deleted successfully")
            
        except Exception as e:
            logger.error(f"Error deleting collection: {e}")
            raise RuntimeError(f"Failed to delete collection: {str(e)}")
    
    def get_collection_stats(self) -> dict:
        """
        Get statistics about the vector store
        
        Returns:
            Dictionary with collection statistics
        """
        try:
            collection = self.vector_store._collection
            count = collection.count()
            
            return {
                "total_documents": count,
                "persist_directory": self.persist_directory
            }
            
        except Exception as e:
            logger.error(f"Error getting collection stats: {e}")
            return {
                "total_documents": 0,
                "persist_directory": self.persist_directory,
                "error": str(e)
            }
