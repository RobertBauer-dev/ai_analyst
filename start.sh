#!/bin/bash

# AI Analyst ERP - Simple Start Script

echo "🤖 AI Analyst ERP - Starting..."

# Check if .env file exists
if [ ! -f .env ]; then
    echo "📋 Creating .env file..."
    echo "OPENAI_API_KEY=your_openai_api_key_here" > .env
    echo "⚠️  Please edit .env file and add your OpenAI API key!"
    echo "   Then run: ./start.sh"
    exit 1
fi

# Check if OpenAI API key is set
if grep -q "your_openai_api_key_here" .env; then
    echo "⚠️  Please set your OpenAI API key in .env file!"
    exit 1
fi

# Build and start services
echo "🐳 Building and starting Docker services..."
docker-compose up --build -d

# Wait for database to be ready
echo "⏳ Waiting for database to be ready..."
sleep 10

# Initialize database
echo "🗄️ Initializing database..."
docker-compose exec ai_analyst python db_init.py

echo "✅ AI Analyst ERP is running!"
echo "🌐 Open your browser: http://localhost:8501"
echo ""
echo "To stop: docker-compose down"
echo "To view logs: docker-compose logs -f"
