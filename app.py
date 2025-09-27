from flask import Flask, request, jsonify, render_template, send_file, url_for
from flask_cors import CORS
import pandas as pd
import qrcode
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.image import MIMEImage
import os
import json
import uuid
from datetime import datetime
import io
import base64
from werkzeug.utils import secure_filename

app = Flask(__name__)
CORS(app)

# Configuration
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['QR_FOLDER'] = 'qr_codes'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size

# Create directories if they don't exist
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
os.makedirs(app.config['QR_FOLDER'], exist_ok=True)
os.makedirs('static', exist_ok=True)

# Global data storage (in production, use a database)
participants_data = []
email_config = {
    'smtp_server': 'smtp.gmail.com',
    'smtp_port': 587,
    'sender_email': '',
    'sender_password': '',
    'sender_name': 'Event Team'
}

# Security configuration
QR_SECURITY = {
    'token': 'SECURE_EVT2025',
    'separator': '|',
    'event_prefix': 'EVT2025'
}

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/config', methods=['GET'])
def get_config():
    return jsonify({
        'email_configured': bool(email_config['sender_email'] and email_config['sender_password']),
        'qr_security': QR_SECURITY
    })

@app.route('/api/email-config', methods=['POST'])
def set_email_config():
    data = request.json
    email_config['sender_email'] = data.get('email', '')
    email_config['sender_password'] = data.get('password', '')
    email_config['sender_name'] = data.get('name', 'Event Team')

    # Test email configuration
    try:
        server = smtplib.SMTP(email_config['smtp_server'], email_config['smtp_port'])
        server.starttls()
        server.login(email_config['sender_email'], email_config['sender_password'])
        server.quit()
        return jsonify({'success': True, 'message': 'Email configuration successful'})
    except Exception as e:
        return jsonify({'success': False, 'message': f'Email configuration failed: {str(e)}'})

@app.route('/api/upload-csv', methods=['POST'])
def upload_csv():
    global participants_data

    if 'file' not in request.files:
        return jsonify({'success': False, 'message': 'No file uploaded'})

    file = request.files['file']
    if file.filename == '':
        return jsonify({'success': False, 'message': 'No file selected'})

    if not file.filename.endswith('.csv'):
        return jsonify({'success': False, 'message': 'Please upload a CSV file'})

    try:
        # Read CSV file
        df = pd.read_csv(file)

        # Validate required columns
        required_columns = ['ticket_id', 'name', 'gender', 'mobile', 'email']
        missing_columns = [col for col in required_columns if col not in df.columns]

        if missing_columns:
            return jsonify({
                'success': False, 
                'message': f'Missing required columns: {", ".join(missing_columns)}'
            })

        # Convert to list of dictionaries
        participants_data = []
        for _, row in df.iterrows():
            participant = {
                'ticket_id': str(row['ticket_id']).strip(),
                'name': str(row['name']).strip(),
                'gender': str(row['gender']).strip(),
                'mobile': str(row['mobile']).strip(),
                'email': str(row['email']).strip(),
                'qr_code': None,
                'qr_data': None,
                'entry_granted': False,
                'used_timestamp': None,
                'created_at': datetime.now().isoformat()
            }
            participants_data.append(participant)

        return jsonify({
            'success': True, 
            'message': f'Successfully loaded {len(participants_data)} participants',
            'count': len(participants_data),
            'participants': participants_data
        })

    except Exception as e:
        return jsonify({'success': False, 'message': f'Error processing CSV: {str(e)}'})

@app.route('/api/participants', methods=['GET'])
def get_participants():
    return jsonify({'participants': participants_data})

@app.route('/api/generate-qr', methods=['POST'])
def generate_qr_codes():
    global participants_data

    if not participants_data:
        return jsonify({'success': False, 'message': 'No participants data found'})

    try:
        generated_count = 0

        for participant in participants_data:
            # Create QR data
            qr_data = f"{QR_SECURITY['event_prefix']}{QR_SECURITY['separator']}{participant['ticket_id']}{QR_SECURITY['separator']}{participant['name']}{QR_SECURITY['separator']}{participant['mobile']}{QR_SECURITY['separator']}{participant['email']}{QR_SECURITY['separator']}{QR_SECURITY['token']}"

            # Generate QR code
            qr = qrcode.QRCode(version=1, box_size=10, border=5)
            qr.add_data(qr_data)
            qr.make(fit=True)

            # Create QR code image
            qr_image = qr.make_image(fill_color="black", back_color="white")

            # Save QR code
            filename = f"qr_{participant['ticket_id']}_{uuid.uuid4().hex[:8]}.png"
            filepath = os.path.join(app.config['QR_FOLDER'], filename)
            qr_image.save(filepath)

            # Update participant data
            participant['qr_code'] = url_for('get_qr_image', filename=filename, _external=True)
            participant['qr_data'] = qr_data
            participant['qr_filename'] = filename

            generated_count += 1

        return jsonify({
            'success': True, 
            'message': f'Generated {generated_count} QR codes successfully',
            'participants': participants_data
        })

    except Exception as e:
        return jsonify({'success': False, 'message': f'Error generating QR codes: {str(e)}'})

@app.route('/api/qr-image/<filename>')
def get_qr_image(filename):
    filepath = os.path.join(app.config['QR_FOLDER'], filename)
    if os.path.exists(filepath):
        return send_file(filepath, mimetype='image/png')
    else:
        return jsonify({'error': 'QR code not found'}), 404

@app.route('/api/send-emails', methods=['POST'])
def send_bulk_emails():
    if not email_config['sender_email'] or not email_config['sender_password']:
        return jsonify({'success': False, 'message': 'Email configuration not set'})

    if not participants_data:
        return jsonify({'success': False, 'message': 'No participants data found'})

    data = request.json
    email_template = data.get('template', '')

    try:
        sent_count = 0
        failed_emails = []

        # Setup SMTP server
        server = smtplib.SMTP(email_config['smtp_server'], email_config['smtp_port'])
        server.starttls()
        server.login(email_config['sender_email'], email_config['sender_password'])

        for participant in participants_data:
            try:
                if not participant.get('qr_code'):
                    failed_emails.append(f"{participant['name']} - No QR code generated")
                    continue

                # Create email
                msg = MIMEMultipart()
                msg['From'] = f"{email_config['sender_name']} <{email_config['sender_email']}>"
                msg['To'] = participant['email']
                msg['Subject'] = "Your Event Ticket - QR Code Inside"

                # Personalize email template
                personalized_message = email_template.replace('{name}', participant['name'])
                personalized_message = personalized_message.replace('{ticket_id}', participant['ticket_id'])

                # Add QR code info to email
                email_body = f"{personalized_message}\n\nYour Ticket ID: {participant['ticket_id']}\nQR Code: Please find your QR code attached or accessible at: {participant['qr_code']}"

                msg.attach(MIMEText(email_body, 'plain'))

                # Attach QR code image if exists
                if participant.get('qr_filename'):
                    qr_path = os.path.join(app.config['QR_FOLDER'], participant['qr_filename'])
                    if os.path.exists(qr_path):
                        with open(qr_path, 'rb') as f:
                            qr_img = MIMEImage(f.read())
                            qr_img.add_header('Content-Disposition', f'attachment; filename=ticket_{participant["ticket_id"]}.png')
                            msg.attach(qr_img)

                # Send email
                server.send_message(msg)
                sent_count += 1

            except Exception as e:
                failed_emails.append(f"{participant['name']} - {str(e)}")

        server.quit()

        return jsonify({
            'success': True,
            'message': f'Sent {sent_count} emails successfully',
            'sent_count': sent_count,
            'failed_count': len(failed_emails),
            'failed_emails': failed_emails
        })

    except Exception as e:
        return jsonify({'success': False, 'message': f'Email sending failed: {str(e)}'})

@app.route('/api/validate-qr', methods=['POST'])
def validate_qr():
    data = request.json
    qr_data = data.get('qr_data', '')

    try:
        # Parse QR data
        parts = qr_data.split(QR_SECURITY['separator'])

        if len(parts) != 6 or parts[0] != QR_SECURITY['event_prefix'] or parts[5] != QR_SECURITY['token']:
            return jsonify({'success': False, 'message': 'Invalid QR code format'})

        ticket_id = parts[1]

        # Find participant
        participant = None
        for p in participants_data:
            if p['ticket_id'] == ticket_id:
                participant = p
                break

        if not participant:
            return jsonify({'success': False, 'message': 'Ticket not found in database'})

        if participant['entry_granted']:
            return jsonify({
                'success': False, 
                'message': 'Ticket already used',
                'used_timestamp': participant['used_timestamp']
            })

        return jsonify({
            'success': True,
            'message': 'Valid ticket',
            'participant': participant
        })

    except Exception as e:
        return jsonify({'success': False, 'message': f'QR validation error: {str(e)}'})

@app.route('/api/grant-entry', methods=['POST'])
def grant_entry():
    data = request.json
    ticket_id = data.get('ticket_id')
    action = data.get('action')  # 'grant' or 'deny'

    # Find participant
    participant = None
    for p in participants_data:
        if p['ticket_id'] == ticket_id:
            participant = p
            break

    if not participant:
        return jsonify({'success': False, 'message': 'Participant not found'})

    if action == 'grant':
        participant['entry_granted'] = True
        participant['used_timestamp'] = datetime.now().isoformat()
        return jsonify({'success': True, 'message': 'Entry granted successfully'})
    else:
        return jsonify({'success': True, 'message': 'Entry denied'})

@app.route('/api/reports', methods=['GET'])
def get_reports():
    total = len(participants_data)
    entries_granted = sum(1 for p in participants_data if p['entry_granted'])
    qr_generated = sum(1 for p in participants_data if p.get('qr_code'))

    return jsonify({
        'total_participants': total,
        'entries_granted': entries_granted,
        'qr_codes_generated': qr_generated,
        'pending_entries': total - entries_granted
    })

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)