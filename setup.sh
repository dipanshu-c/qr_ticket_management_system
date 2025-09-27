#!/bin/bash
# QR Ticket Management System Setup Script

echo "🚀 Setting up QR Ticket Management System..."

# Install Python dependencies
echo "📦 Installing dependencies..."
pip install -r requirements.txt

# Create necessary directories
mkdir -p uploads qr_codes static templates

echo "✅ Setup complete!"
echo ""
echo "📧 Email Configuration:"
echo "Email: dipanshuchaudhary@gmail.com"
echo "App Password: lvld cskd ckzn lguo"
echo ""
echo "🚀 To run the application:"
echo "python app.py"
echo ""
echo "Then open: http://localhost:5000"
