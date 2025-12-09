import smtplib
import os
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import logging
from config import MAIL_SERVER, MAIL_PORT, MAIL_USERNAME, MAIL_PASSWORD

# Ensure logs folder exists
if not os.path.exists('logs'):
    os.makedirs('logs')

logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)
if not logger.handlers:
    file_handler = logging.FileHandler('logs/email.log')
    formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
    file_handler.setFormatter(formatter)
    logger.addHandler(file_handler)

def send_email(recipient_email, subject, html_message):
    try:
        msg = MIMEMultipart("alternative")
        msg['From'] = MAIL_USERNAME
        msg['To'] = recipient_email
        msg['Subject'] = subject

        part = MIMEText(html_message, "html")
        msg.attach(part)
        
        server = smtplib.SMTP(MAIL_SERVER, MAIL_PORT)
        server.starttls()
        server.login(MAIL_USERNAME, MAIL_PASSWORD)
        server.send_message(msg)
        server.quit()
        logger.info(f"Email sent to {recipient_email} with subject: {subject}")
    except Exception as e:
        logger.error(f"Failed to send email to {recipient_email}: {e}")

def format_list(items):
    """Helper to convert list strings into HTML bullet points"""
    if isinstance(items, list):
        return "<ul>" + "".join([f"<li>{item}</li>" for item in items]) + "</ul>"
    return str(items)

def get_feedback_email_html(feedback, name):
    # Logic to handle Status Color
    decision = feedback.get('decision', 'PENDING').upper()
    status_color = "#27ae60" if "APPROVED" in decision else "#c0392b" # Green for Approve, Red for Reject

    html = f"""<!DOCTYPE html>
<html>
<head>
  <meta charset="UTF-8">
  <style>
    body {{
      font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
      background-color: #f4f4f4;
      margin: 0;
      padding: 20px;
    }}
    .container {{
      max-width: 650px;
      margin: auto;
      background: #ffffff;
      padding: 25px;
      border-radius: 8px;
      box-shadow: 0px 4px 10px rgba(0,0,0,0.1);
    }}
    .header {{
      font-size: 22px;
      font-weight: bold;
      color: #34495e;
      border-bottom: 2px solid #ecf0f1;
      padding-bottom: 10px;
      margin-bottom: 20px;
    }}
    .status-box {{
      text-align: center;
      padding: 15px;
      background-color: {status_color};
      color: white;
      font-size: 24px;
      font-weight: bold;
      border-radius: 5px;
      margin-bottom: 20px;
    }}
    .feedback-table {{
      width: 100%;
      border-collapse: collapse;
      margin-bottom: 20px;
    }}
    .feedback-table th {{
      background-color: #2c3e50;
      color: #ffffff;
      padding: 12px;
      text-align: left;
      font-size: 16px;
      width: 30%;
    }}
    .feedback-table td {{
      padding: 12px;
      border: 1px solid #ddd;
      background-color: #fdfdfd;
      color: #333;
      font-size: 15px;
      vertical-align: top;
    }}
    ul {{
      margin: 0;
      padding-left: 20px;
    }}
    li {{
      margin-bottom: 5px;
    }}
    .footer {{
      font-size: 12px;
      color: #95a5a6;
      text-align: center;
      margin-top: 30px;
      border-top: 1px solid #eee;
      padding-top: 15px;
    }}
  </style>
</head>
<body>
  <div class="container">
    <div class="header">Hello {name}, here is your Interview Analysis</div>
    
    <div class="status-box">
      DECISION: {decision}
    </div>

    <p>Based on your recent mock interview, here is a detailed breakdown of your performance:</p>
    
    <table class="feedback-table">
      <tr>
        <th>Risk Level</th>
        <td>{feedback.get('risk_level', 'N/A')}</td>
      </tr>
      <tr>
        <th>Confidence Score</th>
        <td>{feedback.get('confidence_score', 'N/A')}/10</td>
      </tr>
      <tr>
        <th>Summary</th>
        <td>{feedback.get('overall_feedback', 'N/A')}</td>
      </tr>
      <tr>
        <th>🚩 Red Flags</th>
        <td>{format_list(feedback.get('red_flags', ['None']))}</td>
      </tr>
      <tr>
        <th>✅ Strengths</th>
        <td>{format_list(feedback.get('strengths', ['N/A']))}</td>
      </tr>
      <tr>
        <th>⚠️ Improvement Areas</th>
        <td>{format_list(feedback.get('improvement_areas', ['N/A']))}</td>
      </tr>
      <tr>
        <th>Grammar Notes</th>
        <td>{feedback.get('grammar_mistakes', 'N/A')}</td>
      </tr>
    </table>

    <div class="footer">
      This is an AI-generated evaluation for practice purposes only.<br>
      Visa Interview Simulator Team
    </div>
  </div>
</body>
</html>"""
    return html