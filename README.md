# QR Ticket Management System

A complete web application for managing event tickets with QR codes, CSV uploads, and email functionality.

## Features

✅ **Email Configuration**: Set up your Gmail credentials to send QR tickets
✅ **CSV Upload**: Upload participant data with validation  
✅ **QR Generation**: Generate secure QR codes for each participant
✅ **Bulk Email**: Send QR tickets to all participants via email
✅ **Mobile Scanner**: Scan QR codes with camera for entry validation
✅ **Entry Management**: Grant or deny entry with admin controls
✅ **Reports**: View statistics and entry reports

## Quick Setup

### Your Email Configuration
- **Email**: dipanshuchaudhary@gmail.com
- **App Password**: lvld cskd ckzn lguo

### Installation

1. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

2. **Run Application**:
   ```bash
   python app.py
   ```

3. **Open Browser**:
   Go to: http://localhost:5000

### Alternative Setup

**Windows**: Run `setup.bat`
**Linux/Mac**: Run `chmod +x setup.sh && ./setup.sh`

## Usage Guide

### 1. Email Setup
- Go to "Email Setup" tab
- Enter your email: dipanshuchaudhary@gmail.com
- Enter app password: lvld cskd ckzn lguo
- Click "Test & Save Email Configuration"

### 2. Upload Participants
- Go to "CSV Upload" tab
- Upload CSV with columns: ticket_id, name, gender, mobile, email
- Example format:
  ```
  ticket_id,name,gender,mobile,email
  T001,John Doe,Male,9876543210,john@example.com
  T002,Jane Smith,Female,9876543211,jane@example.com
  ```

### 3. Generate QR Codes
- Go to "QR Generator" tab
- Click "Generate All QR Codes"
- View and download individual QR codes

### 4. Send Bulk Emails
- Go to "Bulk Email" tab
- Customize email template
- Click "Send QR Tickets via Email"

### 5. Scan at Entry Gate
- Go to "QR Scanner" tab
- Use camera scanner or manual input
- Grant or deny entry for each participant

### 6. View Reports
- Go to "Reports" tab
- View entry statistics and participant status

## CSV Format

Your CSV file must have exactly these columns:
- `ticket_id`: Unique identifier (e.g., T001, T002)
- `name`: Participant full name
- `gender`: Male/Female
- `mobile`: Phone number
- `email`: Email address for sending tickets

## Security Features

- Secure QR code generation with tokens
- Validation against participant database
- Prevention of ticket reuse
- Entry timestamp tracking
- Admin-only entry approval

## Troubleshooting

### Email Issues
- Make sure you're using an "App Password" not your regular Gmail password
- Enable 2-factor authentication on Gmail first
- Generate app password from: Gmail → Account Settings → Security → 2-Step Verification → App Passwords

### QR Generation Issues
- Check internet connection (uses server-side generation)
- Ensure participants data is uploaded first

### Camera Scanner Issues
- Allow camera permissions in browser
- Use HTTPS for production deployment
- Fallback to manual QR data entry if camera fails

## Production Deployment

For production use:
1. Set up proper SSL certificates
2. Use a production WSGI server (gunicorn, uWSGI)
3. Configure proper database instead of in-memory storage
4. Set up environment variables for sensitive configuration

## Support

Created for event management with full email integration and mobile-optimized QR scanning.
