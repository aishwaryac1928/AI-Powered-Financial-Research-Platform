"""
Document processor for PDF extraction and text chunking
"""

import os
import logging
from typing import List, Dict
from pathlib import Path
import PyPDF2
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain.schema import Document

logger = logging.getLogger(__name__)


class DocumentProcessor:
    """Handles PDF processing and text chunking"""
    
    def __init__(self, chunk_size: int = 1000, chunk_overlap: int = 200):
        """
        Initialize document processor
        
        Args:
            chunk_size: Size of text chunks
            chunk_overlap: Overlap between chunks
        """
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap,
            length_function=len,
            separators=["\n\n", "\n", ". ", " ", ""]
        )
        logger.info(f"DocumentProcessor initialized with chunk_size={chunk_size}")
    
    def extract_text_from_pdf(self, pdf_path: str) -> List[Dict[str, any]]:
        """
        Extract text from PDF file with page numbers
        
        Args:
            pdf_path: Path to PDF file
            
        Returns:
            List of dicts with page content and metadata
        """
        try:
            pages_data = []
            
            with open(pdf_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                total_pages = len(pdf_reader.pages)
                
                logger.info(f"Processing PDF: {pdf_path} ({total_pages} pages)")
                
                for page_num in range(total_pages):
                    page = pdf_reader.pages[page_num]
                    text = page.extract_text()
                    
                    if text.strip():  # Only add non-empty pages
                        pages_data.append({
                            "page_number": page_num + 1,
                            "content": text,
                            "filename": Path(pdf_path).name
                        })
                
                logger.info(f"Extracted {len(pages_data)} pages from {Path(pdf_path).name}")
                return pages_data
                
        except Exception as e:
            logger.error(f"Error extracting PDF {pdf_path}: {e}")
            raise ValueError(f"Failed to process PDF: {str(e)}")
    
    def chunk_documents(self, pages_data: List[Dict[str, any]]) -> List[Document]:
        """
        Split document pages into chunks
        
        Args:
            pages_data: List of page data dicts
            
        Returns:
            List of LangChain Document objects
        """
        try:
            documents = []
            
            for page_data in pages_data:
                # Create LangChain Document for each page
                doc = Document(
                    page_content=page_data["content"],
                    metadata={
                        "filename": page_data["filename"],
                        "page_number": page_data["page_number"]
                    }
                )
                documents.append(doc)
            
            # Split documents into chunks
            chunks = self.text_splitter.split_documents(documents)
            
            logger.info(f"Created {len(chunks)} chunks from {len(pages_data)} pages")
            return chunks
            
        except Exception as e:
            logger.error(f"Error chunking documents: {e}")
            raise ValueError(f"Failed to chunk documents: {str(e)}")
    
    def process_pdf(self, pdf_path: str) -> List[Document]:
        """
        Complete pipeline: Extract PDF and create chunks
        
        Args:
            pdf_path: Path to PDF file
            
        Returns:
            List of document chunks ready for embedding
        """
        logger.info(f"Starting processing of {pdf_path}")
        
        # Extract text from PDF
        pages_data = self.extract_text_from_pdf(pdf_path)
        
        if not pages_data:
            raise ValueError(f"No text extracted from PDF: {pdf_path}")
        
        # Chunk the documents
        chunks = self.chunk_documents(pages_data)
        
        logger.info(f"Successfully processed {pdf_path} into {len(chunks)} chunks")
        return chunks
    
    def process_multiple_pdfs(self, pdf_paths: List[str]) -> List[Document]:
        """
        Process multiple PDF files
        
        Args:
            pdf_paths: List of paths to PDF files
            
        Returns:
            Combined list of document chunks
        """
        all_chunks = []
        
        for pdf_path in pdf_paths:
            try:
                chunks = self.process_pdf(pdf_path)
                all_chunks.extend(chunks)
            except Exception as e:
                logger.error(f"Failed to process {pdf_path}: {e}")
                # Continue processing other files
                continue
        
        logger.info(f"Processed {len(pdf_paths)} PDFs into {len(all_chunks)} total chunks")
        return all_chunks
