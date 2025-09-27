@echo off
echo 🚀 Setting up QR Ticket Management System...

echo 📦 Installing dependencies...
pip install -r requirements.txt

echo 📁 Creating directories...
mkdir uploads 2>nul
mkdir qr_codes 2>nul
mkdir static 2>nul
mkdir templates 2>nul

echo ✅ Setup complete!
echo.
echo 📧 Email Configuration:
echo Email: dipanshuchaudhary@gmail.com
echo App Password: lvld cskd ckzn lguo
echo.
echo 🚀 To run the application:
echo python app.py
echo.
echo Then open: http://localhost:5000
pause
