# RAG Document Q&A System - Setup Instructions

## 📋 System Requirements

- Python 3.8 or higher
- pip package manager
- Git (for cloning)
- 4GB RAM minimum (8GB recommended)
- 2GB free disk space

## 🚀 Quick Setup Guide

### Step 1: Download Files
Download all the provided files and organize them in a single directory:

```
rag-document-qa/
├── main.py
├── streamlit_app.py
├── config.py
├── requirements.txt
├── .env.example
├── Dockerfile
├── docker-compose.yml
├── test_rag_system.py
└── README.md
```

### Step 2: Create Virtual Environment

```bash
# Navigate to project directory
cd rag-document-qa

# Create virtual environment
python -m venv rag_env

# Activate virtual environment
# On Windows:
rag_env\Scripts\activate

# On macOS/Linux:
source rag_env/bin/activate
```

### Step 3: Install Dependencies

```bash
# Upgrade pip
pip install --upgrade pip

# Install all dependencies
pip install -r requirements.txt
```

### Step 4: Environment Configuration

```bash
# Copy environment template
cp .env.example .env

# Edit .env file with your API keys (optional)
# nano .env  # or use any text editor
```

### Step 5: Create Directories

```bash
# Create necessary directories
mkdir uploads
mkdir chromadb_data
```

## 🎯 Running the Application

### Option 1: FastAPI Backend (Recommended)

```bash
# Start the FastAPI server
uvicorn main:app --reload --host 0.0.0.0 --port 8000

# Access the application
# Open browser: http://localhost:8000
```

### Option 2: Streamlit Interface

```bash
# Run Streamlit app
streamlit run streamlit_app.py

# Access the application
# Browser opens automatically: http://localhost:8501
```

### Option 3: Docker Deployment

```bash
# Build and run with Docker
docker-compose up -d

# Access at: http://localhost:8000
```

## 🧪 Testing the System

### Run Unit Tests
```bash
python test_rag_system.py
```

### Test with Sample Queries
1. Upload a PDF document
2. Try these sample questions:
   - "What is machine learning?"
   - "Explain artificial intelligence"
   - "How do neural networks work?"

## 🔧 Configuration Options

### Embedding Models
Edit `config.py` to change embedding models:
- `all-MiniLM-L6-v2` (fast, 384 dimensions)
- `all-mpnet-base-v2` (balanced, 768 dimensions)

### Vector Database Options
- FAISS (default, local)
- ChromaDB (persistent storage)
- Pinecone (cloud-hosted)

### Chunking Settings
Adjust in `config.py`:
- `CHUNK_SIZE`: Size of text chunks (default: 500)
- `CHUNK_OVERLAP`: Overlap between chunks (default: 50)

## ❗ Troubleshooting

### Common Issues

**1. Import Errors**
```bash
# Ensure virtual environment is activated
source rag_env/bin/activate  # or rag_env\Scripts\activate on Windows

# Reinstall dependencies
pip install -r requirements.txt
```

**2. PDF Processing Errors**
```bash
# Install system dependencies (Ubuntu/Debian)
sudo apt-get update
sudo apt-get install python3-dev

# For macOS
brew install python
```

**3. Memory Issues**
- Reduce `CHUNK_SIZE` in config.py
- Process fewer documents at once
- Use smaller embedding models

**4. Port Already in Use**
```bash
# Use different port
uvicorn main:app --port 8080

# Or kill existing process
lsof -ti:8000 | xargs kill -9
```

### Performance Optimization

**For Large Documents:**
1. Increase `MAX_CHUNKS_PER_DOC` in config.py
2. Use FAISS for faster similarity search
3. Enable caching in config

**For Multiple Users:**
1. Use Docker deployment
2. Configure load balancing
3. Use external vector database (Pinecone)

## 📞 Support

If you encounter issues:
1. Check the troubleshooting section above
2. Review error logs in terminal
3. Ensure all dependencies are installed correctly
4. Verify Python version compatibility

## 🎉 Success Checklist

- [ ] Virtual environment created and activated
- [ ] All dependencies installed successfully
- [ ] Directories created (uploads, chromadb_data)
- [ ] Application starts without errors
- [ ] Can upload PDF files
- [ ] Can ask questions and get responses
- [ ] Tests pass successfully

## 📝 Next Steps

After successful setup:
1. Upload your PDF documents
2. Test with sample queries
3. Explore different configuration options
4. Set up API keys for advanced features
5. Deploy to production environment

## 🔒 Security Notes

- Keep API keys secure in .env file
- Don't commit .env file to version control
- Use HTTPS in production
- Validate uploaded files properly
- Set appropriate file size limits