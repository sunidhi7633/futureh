echo import anthropic > test_api.py
echo from decouple import config >> test_api.py
echo. >> test_api.py
echo # Test Claude API >> test_api.py
echo try: >> test_api.py
echo     client = anthropic.Anthropic(api_key=config('ANTHROPIC_API_KEY')) >> test_api.py
echo     response = client.messages.create( >> test_api.py
echo         model="claude-3-haiku-20240307", >> test_api.py
echo         max_tokens=100, >> test_api.py
echo         messages=[{"role": "user", "content": "Say hello"}] >> test_api.py
echo     ) >> test_api.py
echo     print("✅ API Working! Response:", response.content[0].text) >> test_api.py
echo except Exception as e: >> test_api.py
echo     print(f"❌ API Error: {e}") >> test_api.py