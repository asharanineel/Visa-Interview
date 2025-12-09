# import json
# import logging
# import os
# from email_config import send_email, get_feedback_email_html
# from openai import OpenAI
# from dotenv import load_dotenv  # Add this import

# # Load environment variables from .env file
# load_dotenv()

# # Get QWEN API key and base URL from environment variables
# QWEN_API_KEY = os.getenv("QWEN_API_KEY")
# BASE_URL = os.getenv("QWEN_BASE_URL")

# # Initialize QWEN client globally
# try:
#     client = OpenAI(
#         api_key=QWEN_API_KEY,
#         base_url=BASE_URL  # Make sure this is explicitly set
#     )
#     logging.info("Qwen client initialized successfully with custom base URL.")
# except Exception as e:
#     logging.error(f"Error initializing Qwen client: {e}")
#     client = None

# # Set up logging for the agent module
# if not os.path.exists('logs'):
#     os.makedirs('logs')

# logger = logging.getLogger(__name__)
# logger.setLevel(logging.INFO)
# if not logger.handlers:
#     file_handler = logging.FileHandler('logs/agent.log')
#     formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
#     file_handler.setFormatter(formatter)
#     logger.addHandler(file_handler)

# class VisaAgent:
#     def __init__(self, user_data):
#         self.user_data = user_data
#         self.questions_asked = []
#         self.responses = {}
#         self.feedback = None
#         self.memory_cache = {}
#         self.client = client
#         logger.info(f"VisaAgent initialized for user: {user_data.get('user_id')}")
        
#         if client is None:
#             logger.error("OpenAI client not initialized, functionality may be limited.")
#             raise ConnectionError("Failed to initialize OpenAI client. Check API key and base URL.")

#     def generate_question(self):
#         if not self.client:
#             logger.error("OpenAI client not initialized.")
#             return "Error: AI service is unavailable."

#         if len(self.responses) >= 10:
#             logger.info("Maximum responses reached, no more questions generated.")
#             return None
        
#         prompt = (
#             f"User data: {self.user_data}. Previous questions: {self.questions_asked}. "
#             f"Responses so far: {self.responses}. Generate a complete, self-contained, human-like follow-up question that is relevant. "
#             "If the user is answering correctly, appreciate them; if incorrect, politely correct and guide. "
#             "Ensure that the generated question is between 50 and 60 words, ends with proper punctuation, and is not cut off."
#         )
#         try:
#             response = self.client.chat.completions.create(
#                 model="qwen-max-2025-01-25",
#                 max_tokens=100,
#                 messages=[
#                     {
#                         "role": "system",
#                         "content": (
#                             "You are an experienced AI visa officer conducting an immigration interview. "
#                             "Generate complete, coherent questions within 60 words that end with proper punctuation. "
#                             "Emulate natural human conversation with fillers and appropriate tone. Ensure that no question is incomplete or cut off."
#                         )
#                     },
#                     {"role": "user", "content": prompt}
#                 ]
#             )
#             question = response.choices[0].message.content.strip()
#             words = question.split()
#             if len(words) > 60:
#                 question = " ".join(words[:60])
#                 logger.info("Question trimmed to 60 words.")
#             elif len(words) < 50:
#                 logger.info("Generated question has less than 50 words.")
#             if not question.endswith("?"):
#                 question = question.rstrip(".") + "?"
#             self.questions_asked.append(question)
#             logger.info(f"Generated question: {question}")
#             return question
#         except Exception as e:
#             logger.error(f"Error generating question: {e}")
#             return "Error generating question."

#     def store_response(self, answer):
#         if len(self.questions_asked) == 0:
#             logger.warning("No question to store response for.")
#             return "No question to store response for."
        
#         last_question = self.questions_asked[-1]
#         self.responses[last_question] = answer
#         self.memory_cache[last_question] = answer
#         logger.info(f"Stored response for question: {last_question}")
    
#         if len(self.responses) >= 10 and not self.feedback:
#             self.feedback = self.generate_feedback()
    
#     def generate_feedback(self):
#         if not self.client:
#             logger.error("OpenAI client not initialized.")
#             return "Error: AI service is unavailable."
            
#         if self.feedback:
#             logger.info("Feedback already generated, returning cached feedback.")
#             return self.feedback
        
#         feedback_prompt = (
#             f"Analyze the following responses: {json.dumps(self.responses)}. "
#             "Output valid JSON only with the following format exactly: "
#             '{"grammar_mistakes": "<string>", "overall_feedback": "<string>", "strengths": "<string>", '
#             '"weaknesses": "<string>", "confidence": "<string>"}. Do not include any additional text or commentary.'
#         )
        
#         attempts = 3
#         for attempt in range(attempts):
#             try:
#                 response = self.client.chat.completions.create(
#                     model="qwen-max-2025-01-25",
#                     messages=[
#                         {
#                             "role": "system",
#                             "content": "Generate structured feedback in JSON format based solely on the provided user responses."
#                         },
#                         {
#                             "role": "user",
#                             "content": feedback_prompt
#                         }
#                     ]
#                 )
#                 feedback_text = response.choices[0].message.content.strip()
#                 logger.info(f"Feedback attempt {attempt+1}: {feedback_text}")
#                 self.feedback = json.loads(feedback_text)
#                 break
#             except Exception as e:
#                 logger.error(f"Attempt {attempt+1} - JSON decoding error: {e}")
#                 self.feedback = None
        
#         if not self.feedback:
#             self.feedback = {
#                 "grammar_mistakes": "N/A",
#                 "overall_feedback": "Failed to generate structured feedback.",
#                 "strengths": "N/A",
#                 "weaknesses": "N/A",
#                 "confidence": "N/A"
#             }
#             logger.error("All attempts failed. Using fallback feedback.")
        
#         user_email = self.user_data.get("email")
#         if user_email:
#             subject = "Your Visa Interview Feedback"
#             html_body = get_feedback_email_html(self.feedback, self.user_data.get('name', 'User'))
#             send_email(user_email, subject, html_body)
#             logger.info(f"Feedback email sent to {user_email}")
#         else:
#             logger.warning("User email not provided, feedback email not sent.")
        
#         return self.feedback
import os
import json
import logging
from email_config import send_email, get_feedback_email_html
from openai import OpenAI
import config  # Import your config file
from prompts import get_system_prompt, get_evaluation_rubric
from database import get_user_details # Import the MySQL function

# --- Logging Setup ---
if not os.path.exists('logs'):
    os.makedirs('logs')

logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)
if not logger.handlers:
    file_handler = logging.FileHandler('logs/agent.log')
    formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
    file_handler.setFormatter(formatter)
    logger.addHandler(file_handler)

# --- Client Initialization (Using config.py) ---
try:
    qwen_client = OpenAI(
        api_key=config.QWEN_API_KEY,
        base_url=config.QWEN_BASE_URL
    )
    logging.info("Qwen client initialized.")
except Exception as e:
    logging.error(f"Error initializing Qwen client: {e}")
    qwen_client = None

try:
    # Whisper uses the standard OpenAI key
    whisper_client = OpenAI(api_key=config.OPENAI_API_KEY)
    logging.info("Whisper client initialized.")
except Exception as e:
    logging.error(f"Error initializing Whisper client: {e}")
    whisper_client = None


class VisaAgent:
    def __init__(self, user_data):
        self.user_data = user_data
        
        # --- 1. Fetch Email/Name from MySQL ---
        user_id = user_data.get("user_id")
        sql_details = get_user_details(user_id)
        
        if sql_details:
            self.user_data['email'] = sql_details['email']
            self.user_data['name'] = sql_details['name']
            logger.info(f"Loaded details for {user_id}: {self.user_data['email']}")
        else:
            logger.warning(f"Could not load MySQL details for User ID: {user_id}")
        # ----------------------------------------

        self.questions_asked = []
        self.responses = {}
        self.feedback = None
        self.client = qwen_client
        
        # --- 2. Setup Persona ---
        self.visa_type = user_data.get("visa_type", "Tourist")
        self.target_country = user_data.get("target_country", "USA")
        
        self.system_prompt = get_system_prompt(self.visa_type, self.target_country)
        
        if self.client is None:
            raise ConnectionError("AI Client not initialized.")

    def generate_question(self):
        if len(self.responses) >= 10:
            logger.info("Max questions reached.")
            return None
        
        # Contextual Prompt
        prompt = (
            f"Candidate Profile: {self.user_data}. "
            f"Previous Q&A: {self.responses}. "
            "Ask the next logical, investigative follow-up question. "
            "If the last answer was vague, ask for clarification. "
            "Keep the question under 60 words and natural."
        )
        
        try:
            response = self.client.chat.completions.create(
                model="qwen-max-2025-01-25",
                max_tokens=100,
                messages=[
                    {"role": "system", "content": self.system_prompt},
                    {"role": "user", "content": prompt}
                ]
            )
            question = response.choices[0].message.content.strip()
            self.questions_asked.append(question)
            logger.info(f"Generated question: {question}")
            return question
        except Exception as e:
            logger.error(f"Error generating question: {e}")
            return "Could you please elaborate on your plans?"

    def store_response(self, answer):
        if not self.questions_asked:
            logger.warning("No question found to map response to.")
            return
        
        last_question = self.questions_asked[-1]
        self.responses[last_question] = answer
        logger.info(f"Stored response: {answer[:50]}...")
    
    def generate_feedback(self):
        if self.feedback:
            return self.feedback
        
        # Use the robust rubric from prompts.py
        rubric = get_evaluation_rubric()
        prompt = f"Transcript: {json.dumps(self.responses)}. {rubric}"
        
        try:
            response = self.client.chat.completions.create(
                model="qwen-max-2025-01-25",
                response_format={"type": "json_object"},
                messages=[
                    {"role": "system", "content": "You are a Senior Visa Consultant. Output strictly valid JSON."},
                    {"role": "user", "content": prompt}
                ]
            )
            feedback_text = response.choices[0].message.content.strip()
            
            # Clean up potential markdown
            if feedback_text.startswith("```json"):
                feedback_text = feedback_text.replace("```json", "").replace("```", "")
            
            self.feedback = json.loads(feedback_text)
            
            # Send Email
            user_email = self.user_data.get("email")
            if user_email:
                subject = f"Visa Interview Feedback ({self.visa_type})"
                html_body = get_feedback_email_html(self.feedback, self.user_data.get('name', 'User'))
                send_email(user_email, subject, html_body)
            else:
                logger.warning("No email address found. Email skipped.")
                
            return self.feedback
        except Exception as e:
            logger.error(f"Feedback generation failed: {e}")
            # Fallback
            self.feedback = {
                "overall_feedback": "Error generating detailed analysis.",
                "decision": "UNKNOWN"
            }
            return self.feedback