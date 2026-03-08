from dotenv import load_dotenv
import os

load_dotenv()  # This reads your .env file

# Print partial keys (safe way to check)
groq_key = os.getenv("GROQ_API_KEY")
openai_key = os.getenv("OPENAI_API_KEY")
weather_key = os.getenv("WEATHER_API_KEY")

print("Groq key loaded:", "Yes (starts with" if groq_key else "No", 
      groq_key[:10] + "..." if groq_key else "")
print("OpenAI key loaded:", "Yes (starts with" if openai_key else "No", 
      openai_key[:10] + "..." if openai_key else "")
print("Weather key loaded:", "Yes" if weather_key else "No")