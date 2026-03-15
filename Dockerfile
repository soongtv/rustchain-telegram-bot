FROM python:3.11-slim

WORKDIR /app

# Install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy bot
COPY telegram_bot.py .

# Run bot
CMD ["python", "telegram_bot.py"]
