import streamlit as st
import tempfile
import os
import uuid
from datetime import datetime
import numpy as np
import pandas as pd
from typing import List, Dict
import time

# Page configuration
st.set_page_config(
    page_title="RAG Document Q&A System",
    page_icon="📚",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Initialize session state
if 'documents' not in st.session_state:
    st.session_state.documents = {}
if 'chunks' not in st.session_state:
    st.session_state.chunks = []
if 'chat_history' not in st.session_state:
    st.session_state.chat_history = []

def simulate_pdf_extraction(file_bytes, filename):
    """Simulate PDF text extraction (would use PyMuPDF in real implementation)"""
    # Simulate extracted text chunks
    sample_chunks = [
        {
            'text': f"This is sample content from {filename}. Artificial Intelligence has revolutionized many fields through advanced machine learning algorithms. Deep learning models show remarkable performance in NLP tasks.",
            'page': 1,
            'document_name': filename,
            'id': str(uuid.uuid4())
        },
        {
            'text': f"Machine learning from {filename} encompasses supervised, unsupervised, and reinforcement learning paradigms. Feature engineering is crucial for model performance.",
            'page': 2,
            'document_name': filename,
            'id': str(uuid.uuid4())
        },
        {
            'text': f"The transformer architecture from {filename} uses attention mechanisms to process sequences. This has led to breakthrough models like BERT and GPT.",
            'page': 3,
            'document_name': filename,
            'id': str(uuid.uuid4())
        }
    ]
    return sample_chunks

def simulate_embedding_search(query, chunks, max_results=5):
    """Simulate vector similarity search"""
    # Simple keyword-based similarity simulation
    query_lower = query.lower()
    scored_chunks = []
    
    for chunk in chunks:
        score = 0
        chunk_lower = chunk['text'].lower()
        
        # Simple scoring based on keyword matches
        query_words = query_lower.split()
        for word in query_words:
            if word in chunk_lower:
                score += 1
                
        if score > 0:
            chunk_copy = chunk.copy()
            chunk_copy['similarity_score'] = min(score * 0.2, 0.95)  # Normalize score
            scored_chunks.append(chunk_copy)
    
    # Sort by score and return top results
    scored_chunks.sort(key=lambda x: x['similarity_score'], reverse=True)
    return scored_chunks[:max_results]

def generate_answer(query, context_chunks):
    """Generate answer using context"""
    if not context_chunks:
        return "I couldn't find relevant information in the documents to answer your question."
        
    # Combine context
    context = " ".join([chunk['text'] for chunk in context_chunks])
    
    # Simulate intelligent response based on query keywords
    query_lower = query.lower()
    
    if "transformer" in query_lower:
        return f"Based on the documents, transformers are a revolutionary neural network architecture that uses attention mechanisms. The key innovation is the ability to process sequences in parallel rather than sequentially. According to your documents: {context[:300]}..."
        
    elif "machine learning" in query_lower or "ml" in query_lower:
        return f"Machine learning, as described in your documents, is a subset of AI that enables systems to learn from data. It includes supervised, unsupervised, and reinforcement learning approaches. Your documents explain: {context[:300]}..."
        
    elif "feature engineering" in query_lower:
        return f"Feature engineering is the process of selecting and transforming variables for machine learning models. According to your uploaded documents: {context[:300]}..."
        
    else:
        return f"Based on the information in your documents: {context[:400]}... This information was compiled from the most relevant sections of your uploaded PDFs."

def main():
    st.title("📚 RAG Document Q&A System")
    st.markdown("Upload PDF documents and ask questions about their content using AI-powered retrieval and generation.")
    
    # Sidebar
    with st.sidebar:
        st.header("📊 System Status")
        
        # Statistics
        total_docs = len(st.session_state.documents)
        total_chunks = len(st.session_state.chunks)
        st.metric("Documents", total_docs)
        st.metric("Text Chunks", total_chunks)
        
        st.divider()
        
        # Settings
        st.header("⚙️ Settings")
        chunk_size = st.slider("Chunk Size", 200, 1000, 500)
        max_results = st.slider("Max Results", 1, 10, 5)
        similarity_threshold = st.slider("Similarity Threshold", 0.1, 1.0, 0.7)
        
        st.divider()
        
        # Document Management
        st.header("📋 Documents")
        if st.session_state.documents:
            for doc_id, doc_info in st.session_state.documents.items():
                with st.expander(f"📄 {doc_info['name']}", expanded=False):
                    st.write(f"**Pages:** {doc_info['pages']}")
                    st.write(f"**Chunks:** {doc_info['chunks']}")
                    st.write(f"**Uploaded:** {doc_info['upload_time']}")
                    if st.button(f"🗑️ Delete", key=f"del_{doc_id}"):
                        # Remove document and chunks
                        st.session_state.chunks = [
                            c for c in st.session_state.chunks 
                            if c.get('document_id') != doc_id
                        ]
                        del st.session_state.documents[doc_id]
                        st.rerun()
        else:
            st.info("No documents uploaded yet")
    
    # Main tabs
    tab1, tab2, tab3 = st.tabs(["📤 Upload Documents", "💬 Chat with Documents", "📈 Analytics"])
    
    with tab1:
        st.header("Upload PDF Documents")
        st.info("📝 This demo simulates PDF processing. In the full implementation, it would use PyMuPDF for real PDF extraction.")
        
        uploaded_files = st.file_uploader(
            "Choose PDF files",
            type=['pdf'],
            accept_multiple_files=True,
            help="Upload one or more PDF documents to analyze"
        )
        
        if uploaded_files:
            if st.button("🚀 Process Documents", type="primary"):
                progress_bar = st.progress(0)
                status_text = st.empty()
                
                for i, file in enumerate(uploaded_files):
                    status_text.text(f"Processing {file.name}...")
                    
                    # Simulate text extraction
                    file_bytes = file.read()
                    chunks = simulate_pdf_extraction(file_bytes, file.name)
                    
                    if chunks:
                        # Add document info
                        doc_id = str(uuid.uuid4())
                        for chunk in chunks:
                            chunk['document_id'] = doc_id
                            
                        st.session_state.chunks.extend(chunks)
                        
                        # Store document metadata
                        st.session_state.documents[doc_id] = {
                            'id': doc_id,
                            'name': file.name,
                            'pages': len(set(c['page'] for c in chunks)),
                            'chunks': len(chunks),
                            'upload_time': datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                        }
                        
                        st.success(f"✅ Processed {file.name}: {len(chunks)} chunks")
                    else:
                        st.error(f"❌ Failed to process {file.name}")
                    
                    progress_bar.progress((i + 1) / len(uploaded_files))
                
                status_text.text("✅ All documents processed!")
                time.sleep(1)
                status_text.empty()
                progress_bar.empty()
                st.rerun()
    
    with tab2:
        st.header("Chat with Your Documents")
        
        if not st.session_state.chunks:
            st.warning("📝 Please upload some documents first to start asking questions.")
            return
            
        # Display chat history
        for message in st.session_state.chat_history:
            if message['type'] == 'user':
                with st.chat_message("user"):
                    st.write(message["content"])
            else:
                with st.chat_message("assistant"):
                    st.write(message["content"])
                    
                    # Show sources
                    if 'sources' in message and message['sources']:
                        with st.expander("📚 Sources", expanded=False):
                            for source in message['sources']:
                                st.markdown(f"""
                                **📄 {source['document']} (Page {source['page']})**  
                                *Similarity: {source['similarity_score']:.2f}*  
                                {source['text'][:200]}...
                                """)
        
        # Sample questions
        st.subheader("💡 Try these sample questions:")
        sample_questions = [
            "What is the transformer architecture?",
            "How does machine learning work?",
            "What is feature engineering?",
            "Explain artificial intelligence"
        ]
        
        cols = st.columns(2)
        for i, question in enumerate(sample_questions):
            if cols[i % 2].button(question, key=f"sample_{i}"):
                st.session_state['sample_query'] = question
                st.rerun()
        
        # Query input
        if 'sample_query' in st.session_state:
            query = st.session_state.pop('sample_query')
        else:
            query = st.chat_input("Ask a question about your documents...")
        
        if query:
            # Add user message
            st.session_state.chat_history.append({
                'type': 'user',
                'content': query,
                'timestamp': datetime.now()
            })
            
            # Search for relevant chunks
            with st.spinner("🔍 Searching documents..."):
                similar_chunks = simulate_embedding_search(query, st.session_state.chunks, max_results)
            
            # Generate answer
            with st.spinner("🧠 Generating response..."):
                answer = generate_answer(query, similar_chunks)
                
                # Format sources
                sources = []
                for chunk in similar_chunks:
                    sources.append({
                        'document': chunk['document_name'],
                        'page': chunk['page'],
                        'text': chunk['text'],
                        'similarity_score': chunk['similarity_score']
                    })
                
                # Add assistant message
                st.session_state.chat_history.append({
                    'type': 'assistant',
                    'content': answer,
                    'sources': sources,
                    'timestamp': datetime.now()
                })
            
            st.rerun()
    
    with tab3:
        st.header("📈 Analytics & Insights")
        
        if not st.session_state.chunks:
            st.info("Upload documents to see analytics")
            return
            
        # Document statistics
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.metric("Total Documents", len(st.session_state.documents))
        with col2:
            st.metric("Total Chunks", len(st.session_state.chunks))
        with col3:
            st.metric("Chat Messages", len(st.session_state.chat_history))
        
        # Document breakdown
        if st.session_state.documents:
            doc_data = []
            for doc in st.session_state.documents.values():
                doc_data.append({
                    'Document': doc['name'],
                    'Pages': doc['pages'],
                    'Chunks': doc['chunks'],
                    'Upload Time': doc['upload_time']
                })
            
            df = pd.DataFrame(doc_data)
            st.subheader("📋 Document Details")
            st.dataframe(df, use_container_width=True)
            
            # Charts
            st.subheader("📊 Visual Analytics")
            col1, col2 = st.columns(2)
            
            with col1:
                st.bar_chart(df.set_index('Document')[['Pages']])
            
            with col2:
                st.bar_chart(df.set_index('Document')[['Chunks']])
        
        # Chat history analysis
        if st.session_state.chat_history:
            st.subheader("💬 Chat Analysis")
            user_messages = [msg for msg in st.session_state.chat_history if msg['type'] == 'user']
            st.write(f"**Total Questions Asked:** {len(user_messages)}")
            
            if user_messages:
                recent_questions = [msg['content'] for msg in user_messages[-5:]]
                st.write("**Recent Questions:**")
                for i, q in enumerate(recent_questions, 1):
                    st.write(f"{i}. {q}")

if __name__ == "__main__":
    main()