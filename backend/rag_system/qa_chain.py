"""
QA Chain using Google Gemini for question answering
Updated to use direct Gemini API instead of LangChain wrapper
"""

import os
import logging
from typing import List, Dict
import google.generativeai as genai
from langchain.schema import Document

logger = logging.getLogger(__name__)


class QAChain:
    """Handles question answering using Gemini and retrieved context"""
    
    def __init__(self, vector_store_manager, gemini_api_key: str):
        """
        Initialize QA chain with Gemini
        
        Args:
            vector_store_manager: VectorStoreManager instance
            gemini_api_key: Google Gemini API key
        """
        self.vector_store = vector_store_manager
        
        # Initialize Gemini model (free tier)
        logger.info("Initializing Google Gemini 2.5 Flash...")
        genai.configure(api_key=gemini_api_key)
        self.model = genai.GenerativeModel('models/gemini-2.5-flash')
        
        logger.info("QAChain initialized successfully")
    
    def _create_prompt(self, context: str, question: str) -> str:
        """
        Create prompt for QA
        
        Returns:
            Formatted prompt string
        """
        prompt = f"""You are a financial research assistant analyzing investment documents. 
Use the following context from financial documents to answer the question accurately.

Context from documents:
{context}

Question: {question}

Instructions:
1. Provide a clear, concise answer based ONLY on the context provided
2. If the context doesn't contain enough information, say so
3. Cite specific information from the context when possible
4. For financial data, be precise with numbers and dates
5. Maintain a professional, analytical tone

Answer:"""
        
        return prompt
    
    def answer_question(
        self, 
        query: str, 
        max_results: int = 3
    ) -> Dict[str, any]:
        """
        Answer a question using RAG pipeline
        
        Args:
            query: User's question
            max_results: Number of context documents to retrieve
            
        Returns:
            Dictionary with answer and source documents
        """
        try:
            logger.info(f"Processing query: '{query}'")
            
            # Step 1: Retrieve relevant documents with scores
            results_with_scores = self.vector_store.similarity_search_with_score(
                query=query,
                k=max_results
            )
            
            if not results_with_scores:
                return {
                    "answer": "I couldn't find any relevant information in the uploaded documents to answer your question.",
                    "sources": [],
                    "confidence_score": 0.0
                }
            
            # Step 2: Extract documents and scores
            documents = [doc for doc, score in results_with_scores]
            scores = [score for doc, score in results_with_scores]
            
            # Step 3: Prepare context from retrieved documents
            context = self._format_context(documents)
            
            # Step 4: Create prompt
            prompt = self._create_prompt(context, query)
            
            # Step 5: Generate answer using Gemini (Direct API)
            logger.info("Generating answer with Gemini...")
            response = self.model.generate_content(prompt)
            answer = response.text
            
            # Step 6: Calculate confidence score based on relevance scores
            # ChromaDB uses L2 distance - typical good matches are 0.5-1.5
            # Adjust scoring to reflect real-world semantic search performance
            if scores and len(scores) > 0:
                avg_distance = sum(scores) / len(scores)
                # Realistic confidence mapping for ChromaDB L2 distances:
                # 0.0-1.0 = Excellent to Good (70-100%)
                # 1.0-1.5 = Moderate (40-70%)
                # 1.5-2.0 = Poor (10-40%)
                # 2.0+ = Very Poor (0-10%)
                if avg_distance <= 1.0:
                    confidence_score = 0.70 + (1.0 - avg_distance) * 0.30  # 70-100%
                elif avg_distance <= 1.5:
                    confidence_score = 0.40 + (1.5 - avg_distance) * 0.60  # 40-70%
                elif avg_distance <= 2.0:
                    confidence_score = 0.10 + (2.0 - avg_distance) * 0.60  # 10-40%
                else:
                    confidence_score = max(0.0, 0.10 - (avg_distance - 2.0) * 0.10)  # 0-10%
            else:
                confidence_score = 0.0
            
            # Step 7: Format source documents
            sources = self._format_sources(documents, scores)
            
            logger.info(f"Successfully generated answer with {len(sources)} sources")
            
            return {
                "answer": answer,
                "sources": sources,
                "confidence_score": round(confidence_score, 2)
            }
            
        except Exception as e:
            logger.error(f"Error answering question: {e}")
            raise RuntimeError(f"Failed to generate answer: {str(e)}")
    
    def _format_context(self, documents: List[Document]) -> str:
        """
        Format retrieved documents into context string
        
        Args:
            documents: List of retrieved documents
            
        Returns:
            Formatted context string
        """
        context_parts = []
        
        for i, doc in enumerate(documents, 1):
            filename = doc.metadata.get("filename", "Unknown")
            page_num = doc.metadata.get("page_number", "N/A")
            content = doc.page_content
            
            context_parts.append(
                f"[Source {i}: {filename}, Page {page_num}]\n{content}\n"
            )
        
        return "\n".join(context_parts)
    
    def _format_sources(self, documents: List[Document], scores: List[float]) -> List[Dict]:
        """
        Format source documents for API response
        
        Args:
            documents: List of retrieved documents
            scores: Relevance scores (distances from ChromaDB)
            
        Returns:
            List of formatted source dictionaries
        """
        sources = []
        
        for doc, score in zip(documents, scores):
            # ChromaDB returns L2 distances - convert to percentage
            # Realistic mapping: 0.5-1.0 = excellent, 1.0-1.5 = good, 1.5-2.0 = moderate
            if score is not None and not (isinstance(score, float) and score != score):  # Check for NaN
                if score <= 1.0:
                    similarity_percentage = 70.0 + (1.0 - score) * 30.0  # 70-100%
                elif score <= 1.5:
                    similarity_percentage = 40.0 + (1.5 - score) * 60.0  # 40-70%
                elif score <= 2.0:
                    similarity_percentage = 10.0 + (2.0 - score) * 60.0  # 10-40%
                else:
                    similarity_percentage = max(0.0, 10.0 - (score - 2.0) * 10.0)  # 0-10%
            else:
                similarity_percentage = 0.0
            
            source = {
                "filename": doc.metadata.get("filename", "Unknown"),
                "page_number": doc.metadata.get("page_number"),
                "content": doc.page_content[:300] + "..." if len(doc.page_content) > 300 else doc.page_content,
                "score": round(similarity_percentage / 100, 2)  # Convert back to 0-1 for API
            }
            sources.append(source)
        
        return sources
    
    def batch_answer_questions(self, queries: List[str], max_results: int = 3) -> List[Dict]:
        """
        Answer multiple questions in batch
        
        Args:
            queries: List of questions
            max_results: Number of context documents per query
            
        Returns:
            List of answer dictionaries
        """
        answers = []
        
        for query in queries:
            try:
                answer = self.answer_question(query, max_results)
                answers.append({
                    "query": query,
                    "result": answer,
                    "status": "success"
                })
            except Exception as e:
                logger.error(f"Error processing query '{query}': {e}")
                answers.append({
                    "query": query,
                    "result": None,
                    "status": "error",
                    "error": str(e)
                })
        
        return answers
