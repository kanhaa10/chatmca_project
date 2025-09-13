import json
import requests
from django.shortcuts import render
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.conf import settings

def chat_view(request):
    """
    Renders the main chat interface.
    """
    return render(request, 'chatbot/chat.html')

@csrf_exempt
def get_response(request):
    """
    Handles the AJAX request from the frontend, sends the user's message
    to the Gemini API, and returns the bot's response.
    """
    if request.method == 'POST':
        try:
            # Decode the request body to get the user's message
            body = json.loads(request.body.decode('utf-8'))
            user_message = body.get('message')
            
            if not user_message:
                return JsonResponse({'error': 'No message provided'}, status=400)

            # Get the API Key from Django settings
            api_key = settings.GEMINI_API_KEY
            if not api_key or api_key == "YOUR_GEMINI_API_KEY":
                return JsonResponse({'error': 'API key not configured'}, status=500)

            # The URL for the Gemini API - UPDATED to use the latest flash model
            api_url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-flash-latest:generateContent?key={api_key}"
            
            # The payload for the API request
            payload = {
                "contents": [
                    {
                        "parts": [
                            {"text": user_message}
                        ]
                    }
                ]
            }
            
            headers = {
                "Content-Type": "application/json"
            }

            # Make the POST request to the Gemini API
            response = requests.post(api_url, json=payload, headers=headers)
            response.raise_for_status() # Raise an exception for bad status codes

            # Extract the text response from the API result
            result = response.json()
            
            # Navigate the JSON structure to find the bot's message
            # A check is added for safety in case the structure is unexpected
            candidates = result.get('candidates', [])
            if candidates and 'content' in candidates[0] and 'parts' in candidates[0]['content']:
                bot_message = candidates[0]['content']['parts'][0]['text']
            else:
                # Fallback message if the expected response structure isn't found
                bot_message = "I'm sorry, I couldn't process that. Let's try something else."

            return JsonResponse({'response': bot_message})

        except json.JSONDecodeError:
            return JsonResponse({'error': 'Invalid JSON in request'}, status=400)
        except requests.exceptions.RequestException as e:
            return JsonResponse({'error': f'API request failed: {e}'}, status=500)
        except Exception as e:
            return JsonResponse({'error': f'An unexpected error occurred: {e}'}, status=500)

    return JsonResponse({'error': 'Invalid request method'}, status=405)

